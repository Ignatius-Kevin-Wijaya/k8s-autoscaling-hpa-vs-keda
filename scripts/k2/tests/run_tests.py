"""Run the test_* functions of the K2 test modules without pytest (the bundled Windows interpreter has none).

  PYTHONUTF8=1 tools/python312/python.exe scripts/k2/tests/run_tests.py            # all scripts/k2/tests/test_*.py
  PYTHONUTF8=1 tools/python312/python.exe scripts/k2/tests/run_tests.py FILE ...
The same files also run under pytest.
"""

import importlib.util
import sys
import traceback
from pathlib import Path

paths = [Path(p) for p in sys.argv[1:]] or sorted(Path(__file__).resolve().parent.glob("test_*.py"))
fails = total = 0
for path in paths:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for name in sorted(n for n in dir(module) if n.startswith("test_")):
        total += 1
        try:
            getattr(module, name)()
            print(f"PASS {path.name}::{name}", flush=True)
        except Exception:
            fails += 1
            print(f"FAIL {path.name}::{name}", flush=True)
            traceback.print_exc()
print(f"{total - fails}/{total} passed", flush=True)
sys.exit(1 if fails else 0)
