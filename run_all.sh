#!/bin/sh
# One recorded command: unit + security + registry + migration + auth + UI checks.
set -u
mkdir -p build-evidence
{
echo "=== hark-open unit/security/registry/migration/auth suites ==="
(cd hark-open && python3 -m unittest discover -s tests -v)
echo "=== web-engineering workflow checks ==="
python3 web-engineering/check.py
echo "=== UI static checks (phone width DOM) ==="
python3 ui_check.py
} 2>&1 | tee build-evidence/all_tests.log
