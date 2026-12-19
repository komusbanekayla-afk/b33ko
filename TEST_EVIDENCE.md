# TEST EVIDENCE (exact counts, 18 Dec 2026)
Command: ./run_all.sh -> build-evidence/all_tests.log
Labels: In v1.0 = real code + test here. Mock-tested = mocks/fakes, no live
service. Browser-tested = needs a browser (NOT done here). Flag-gated = off by
default, adapter tested. Blueprint = planned only. Unverified = not tested.
- Python unittest: Ran 89 tests, 89 pass, 0 fail, 0 skipped. (local + mock)
- web-engineering/check.py: 14/14 PASS.
- ui_check.py (app.html DOM, phone width): 22/22 PASS.
- Mini App controls verified by DOM + endpoint tests; live in-Telegram: NOT TESTED;
  initData login: NOT IMPLEMENTED. Live browser: Unverified.
- server_smoke.py (live localhost): 11/11 PASS.
- edge_probe.py: 4/4 PASS.
- worker.ts: tsc --noEmit PASS (scaffold, Flag-gated, deploy Unverified).
- Catalog: In v1.0 (103 rows enforced by test). Telegram/providers/MCP/Docker/
  Stripe/Slack/SMS/OAuth/R2/S3/publish: Flag-gated or Unverified (no creds,
  nothing live-claimed).
