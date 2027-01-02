# REIA engineering roadmap

[Setup and current behavior](README.md) · [Live application](https://ishank-real-estate-analysis.vercel.app/) · [Health](https://ishank-real-estate-analysis.vercel.app/api/health)

The public calculator in `hosted/main.py` returns a five-year scenario and a PostgreSQL usage count. The rule-based Streamlit assessment and training targets in `src/features.py` are separate. City heuristics cannot establish future market performance.

The following work is planned. Complete each phase’s acceptance checks before promoting the next release.

## Phase 1 · Immediate hardening and technical debt

- [x] Extract pure payment, balance and cash-flow functions from `hosted/main.py`. Give rupees, lakh, months and percentage inputs explicit names. Retain full precision until display.
- [x] Test five-year terms at zero interest, 100% down payment, a full loss of property value and costs exceeding rent. Compare month 60 with an independent amortization schedule.
- [x] Handle a failed `count_run()` write explicitly. Show a retryable error in `hosted/app.js` and prevent late responses from overwriting a newer calculation.

**Acceptance** A ₹12 lakh purchase with half down over five years at zero interest returns ₹10,000 per month and zero final debt. Invalid fields return 422. A disconnected counter produces a controlled response.

**Phase 1 verification** — Separated the property calculations from HTTP, tested zero-interest and loss scenarios and made counter failures retryable. 3 tests, release build and live API checks.

## Phase 2 · Production infrastructure and CI/CD

- [x] Move creation of `requests_by_day` into a versioned migration. Give development, preview and production separate databases and restrict the application role to counter operations.
- [x] Build a multi-stage Dockerfile using `hosted/requirements.txt` in a wheel builder. Run FastAPI as a non-root user. Add `docker-compose.yml` with a health-checked PostgreSQL service, migration and API.
- [x] Add GitHub Actions for Ruff, unit and integration tests, an image build and a mobile form check. Publish only `hosted/` to Vercel. Keep the previous deployment compatible with the migrated counter schema.

**Acceptance** Starting Compose on an empty volume and restarting it retain a single UTC counter row. Verify `GET /api/health` and `POST /api/calculate` in preview, then rehearse reverting the application.

**Phase 2 verification**

Compose exercised the mobile form and restarted the API with one daily counter row. The protected preview and production passed health and calculation checks with scoped counter roles. Rehearse rollback on a disposable database before relying on the recovery path.

The release used the Vercel CLI. The optional Actions deployment job still needs repository settings and a production token.

## Phase 3 · Observability and benchmarking

- [ ] Log structured JSON containing request ID, route, status, release, calculation time and database time. Exclude form data, derived values and connection strings.
- [ ] Run a fixed matrix of rates, terms and growth assumptions on every build. Track absolute error before currency formatting and benchmark 100 warm requests separately from cold starts.

**Acceptance** Require agreement within ₹0.01 for reference outputs and investigate a p95 latency increase above 20% on the same runner. Simulate a counter outage to test the alert.

## Phase 4 · Advanced feature expansion

- [ ] Add a side-by-side five-year view with explicit vacancy months and maintenance reserves. Calculate a break-even rent and list costs excluded from the scenario.
- [ ] Keep `src/train.py` experiments separate. Before introducing predictive overlays, obtain authorized dated sale outcomes, hold out later dates by city and compare with a simple baseline.

**Acceptance** With vacancy and reserves set to zero the comparison reproduces the original scenario. The page labels every assumption and shows no model estimate without approved validation evidence.
