#!/usr/bin/env bash
# Topik A (Part 23 §23.12 butir 4) — run the shipping-rate-service unit tests INSIDE the locked service image, so they
# run against exactly the dependency set the experiment uses (constraints.txt, R56). Run inside WSL from the
# repository root:
#   scripts/k2/test-service-image.sh [image]      (default: the content-hash tag kind-up.sh builds)
# The tests are plain functions run by scripts/k2/tests/run_tests.py (no pytest in the image).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
dir="${ROOT}/backend/services/shipping-rate-service"
if [[ $# -ge 1 ]]; then
  ref="$1"
else
  hash=$(cd "${dir}" && find . -type f ! -path '*/__pycache__/*' ! -name '*.pyc' ! -name '*.db' -print0 \
    | sort -z | xargs -0 cat | tr -d '\r' | sha256sum | cut -c1-12)
  ref="k2-local/shipping-rate-service:${hash}"
  docker image inspect "${ref}" &>/dev/null || docker build -q -t "${ref}" "${dir}" >/dev/null
fi
echo "[k2-test] image ${ref} ($(docker image inspect -f '{{.Id}}' "${ref}"))"
docker run --rm -v "${ROOT}/scripts/k2/tests/run_tests.py:/runner/run_tests.py:ro" -w /app --entrypoint python "${ref}" \
  /runner/run_tests.py tests/test_admission_control.py tests/test_bulkhead.py tests/test_metrics_port.py
