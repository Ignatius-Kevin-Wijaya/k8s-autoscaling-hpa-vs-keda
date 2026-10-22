"""
Raw k6 data of one K2 run: per-request records and the primary outcome (standard library only).

Definitions — the K1 ones (scripts/pilot_openloop.py), restated for K2 (Part 19 §19.3.8):
  * latency = req_e2e_duration: client wall-clock time per request, incl. the TCP connect;
  * a request belongs to the time it STARTED (end time - latency);
  * a request is "failed" when its status is outside 200-399 (timeouts are status 0, shed 503);
  * a request is "bad" when it failed OR took longer than the SLO;
  * fraction bad (primary outcome) = bad / sent, over requests started in k6 t in [120 s, 540 s);
  * k6 t = 0 is the scenario start in the SCENARIO_START log line.
"""

import gzip
import json
import re
from datetime import datetime, timezone
from pathlib import Path

LOAD_WINDOW = (120.0, 540.0)
ONSET = 120.0
PEAK_WINDOWS = {"spike": (130.0, 540.0), "gradual": (420.0, 540.0), "spike-tail": (130.0, 540.0)}

_SEC = {}
_TZ = re.compile(r"([+-])(\d\d):(\d\d)$")


def parse_time(text):
    """RFC 3339 with up to ns precision -> epoch seconds."""
    key = text[:19]
    base = _SEC.get(key)
    if base is None:
        base = datetime.strptime(key, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
        _SEC[key] = base
    rest, offset = text[19:], 0.0
    if rest.endswith("Z"):
        rest = rest[:-1]
    else:
        m = _TZ.search(rest)
        if m:
            offset = (1 if m.group(1) == "+" else -1) * (int(m.group(2)) * 3600 + int(m.group(3)) * 60)
            rest = rest[: m.start()]
    return base + (float("0" + rest) if rest.startswith(".") else 0.0) - offset


def _logs(run_dir: Path):
    """k6's own log file (k6-console.log, fetched with the raw data) first, then the container log."""
    for name in ("k6-console.log", "k6-output.log"):
        try:
            yield (run_dir / name).read_text(errors="ignore")
        except OSError:
            continue


def scenario_start(run_dir: Path):
    """Epoch seconds of the first SCENARIO_START line, or None."""
    for text in _logs(run_dir):
        m = re.search(r"SCENARIO_START name=(\S+) start_ms=(\d+)", text)
        if m:
            return int(m.group(2)) / 1000.0
    return None


def scenario_starts(run_dir: Path) -> dict:
    """{scenario name: epoch seconds} from every SCENARIO_START line (one per ladder step)."""
    out = {}
    for text in _logs(run_dir):
        for m in re.finditer(r"SCENARIO_START name=(\S+) start_ms=(\d+)", text):
            out.setdefault(m.group(1), int(m.group(2)) / 1000.0)
    return out


def load(run_dir: Path) -> dict:
    """Per-request records from k6-results.json.gz: lists start, ms, status (+ dropped iteration times)."""
    start, ms, status, scenario, dropped = [], [], [], [], []
    with gzip.open(run_dir / "k6-results.json.gz", "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"Point"' not in line:
                continue
            i = line.rfind('"metric":')
            j = line.find('"', i + 9) if i >= 0 else -1
            name = line[j + 1: line.find('"', j + 1)] if j >= 0 else ""
            if name not in ("req_e2e_duration", "dropped_iterations"):
                continue
            try:
                point = json.loads(line)
            except json.JSONDecodeError:
                continue
            data = point["data"]
            tags = data.get("tags") or {}
            if tags.get("group", "").startswith("::setup") or tags.get("scenario") in (None, "", "setup", "teardown"):
                continue
            t = parse_time(data["time"])
            if name == "dropped_iterations":
                dropped.append((t, float(data["value"])))
                continue
            value = float(data["value"])
            start.append(t - value / 1000.0)
            ms.append(value)
            status.append(int(tags.get("status", "0") or 0))
            scenario.append(tags.get("scenario"))
    t0 = scenario_start(run_dir)
    t0_source = "SCENARIO_START"
    if t0 is None and start:
        # Fallback: an arrival-rate scenario starts its first iteration at its own t = 0, so the earliest
        # request start is the scenario start to within one inter-arrival time.
        t0, t0_source = min(start), "first request (fallback)"
    return {"start": start, "ms": ms, "status": status, "scenario": scenario, "dropped": dropped,
            "t0": t0, "t0_source": t0_source if t0 is not None else None, "starts": scenario_starts(run_dir)}


def window_outcome(raw: dict, slo_ms: float, window=LOAD_WINDOW) -> dict:
    """Fraction bad and its components over requests started in [t0 + a, t0 + b)."""
    t0 = raw["t0"]
    if t0 is None:
        return {"error": "no SCENARIO_START"}
    a, b = t0 + window[0], t0 + window[1]
    n = failed = shed = slow = 0
    for s, d, st in zip(raw["start"], raw["ms"], raw["status"]):
        if a <= s < b:
            n += 1
            if not (200 <= st < 400):
                failed += 1
                shed += st == 503
            elif d > slo_ms:
                slow += 1
    return {"sent": n, "failed": failed, "shed": shed, "slow": slow,
            "fraction_bad": (failed + slow) / n if n else None,
            "fraction_failed": failed / n if n else None,
            "fraction_slow": slow / n if n else None,
            "dropped_iterations": sum(v for t, v in raw["dropped"])}
