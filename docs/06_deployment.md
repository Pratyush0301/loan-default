# Milestone 7: deployment (prepared, not published)

## Plan
Same pattern as crop-yield: one Docker container (API plus built website), free web service on Render defined by `deploy/render.yaml` (`loan-default-lab`, free plan, health check `/api/health`), deployed from a small public GitHub repo that holds only the bundle.

## What is built
- `deploy/` templates and `scripts/m7_bundle.py` -> `deploy/bundle/` (0.3 MB): `api.py`, `scorer.py`, built site, `site.json`, `scorer.json`, Dockerfile, requirements (fastapi, uvicorn pinned), README with credit and licence note.
- The bundle holds aggregates and the typed-in scorer only: no raw or processed loan files, no scikit-learn, no pandas. Run `m5_business.py`, `m6_build.py`, build the web app, then `m7_bundle.py`.

## Tested locally in Docker
Image builds; runs as a non-root user; `/api/health` and the page return 200; scoring works; an unknown field gets 422; security headers present; the 120-requests-a-minute limit returns 429 after the limit (13 of 130 quick calls refused, some earlier calls counted).

## Decisions and limits
- Free hosting sleeps after inactivity (first visit may take about a minute) and has no uptime promise.
- The rate limiter is in memory in one process; behind Render's proxy it keys on the last forwarded address.
- Public repo name proposal: `loan-default-deploy`; code repository (README, report, tests) comes in Milestone 8.
- Licence: only aggregates are published, credit is on the site and in the bundle README.

## To publish (needs approval)
1. Create the public repo `Pratyush0301/loan-default-deploy` and push `deploy/bundle` (own git repo). Done 2026-12-20; live at https://loan-default-lab.onrender.com.
2. In Render: New > Blueprint > that repo; send me the `.onrender.com` address and I check the live pages and request limit.

## Not done
Nothing is pushed or deployed. No custom domain, no monitoring or alerting of the live service.
