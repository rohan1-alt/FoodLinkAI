# FoodLinkAI

**Plan a surplus offer before closing. Verify the handoff by pickup code.**

Donors estimate a provisional basket, confirm eligible food and post a weighed quantity. NGOs and volunteers claim donations, plan stops and verify collection. The impact dashboard counts completed pickups.

[Study draft](research/Paper.pdf) · [Daily observations](research/daily.csv) · [Evaluation](research/metrics.json) · [Data credits](NOTICE.md)

## Start locally

Use 64-bit Python 3.12. In the extracted FoodLinkAI directory on Windows PowerShell run

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe start.py
~~~

On macOS or Linux run

~~~sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python start.py
~~~

Both archives include the built frontend. Open **http://127.0.0.1:8000** and use **/docs** for the API. The launcher creates a local secret in .env and SQLite tables in dev.db. Keep both private. A source checkout without frontend/dist needs the build below before starting. Only load trusted joblib files.

## Try a rescue

1. Register a donor. Expand Bakery planner and calculate the example. With 100 loaves, the model reserves 67 for potential sales, leaves 33 as a provisional offer and flags another 28 for recount.
2. Confirm the recipient accepts the mix. Check product restrictions, weigh eligible stock and post in kg with coordinates and expiry. Only the donor sees the pickup code. Use fictional data for demos.
3. In a second browser profile register an NGO or volunteer. Save coordinates, claim the listing and review the route. Enter the code at handoff. Visit /impact to check the recorded kilograms. Meal and carbon equivalents are illustrative conversions.
4. The planner never posts automatically. Donation priority uses remaining time at posting, perishability and weight. It cannot determine food safety.

## Reproduce the study

From the root with the Python environment activated run

~~~sh
python -m research.train
python -m pytest -q
~~~

Training replaces ai/models/basket.joblib and the evaluation outputs. Restart the server afterwards. To rebuild daily.csv from the cited mirror first run python research/prepare.py "Bakery sales.csv". Columns before0–2 and after0–2 count traditional baguettes, baguettes and banettes in that order. Missing trading dates are excluded. The raw file has 234,005 rows. The chronological split is 360 training dates, 120 calibration dates and 120 test dates.

| Test question | Result | Comparator |
|---|---:|---:|
| Any evening bread sales | Forest 95.83% accuracy | Weekday rule 95.83% |
| At least 40 units sold | Forest 73.33% accuracy | Weekday rule 45.00% |
| Evening unit forecast | Boosting 11.68 MAE | Weekday median 18.31 |
| Upper sales reserve | Forest 117/120 covered | Boosting 110/120 |

The planner uses the direct pooled forest. The study also compares item forecasts calibrated individually and jointly. Stock levels of 40, 60 and 80 loaves are scenarios. Actual waste reduction was not measured. Edit research/Paper.md or research/Paper.tex. Use XeLaTeX for the independent LaTeX layout.

## Build and operate

Use Node 24 in frontend. Run npm ci, npm run lint and npm run build. Restart Python. For development use npm run dev with the backend on port 8000. VITE_API_URL overrides the API path at build time. Production bundles default to the same origin. Health checks use /health.

Set a random SECRET_KEY of at least 32 characters, DATABASE_URL and intended CORS origins in app/main.py for a hosted deployment. Optional TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID enable a claim alert to one configured chat. Local tests cover SQLite. Validate PostgreSQL migrations, TLS, access controls, retention, throttling and backup recovery before a public pilot. Registration is self-service. Signed-in users can see pickup coordinates and the leaderboard displays names. Use test records until privacy and verification controls are reviewed.

When updating an existing installation, retire the old urgency_model.joblib, ai/train_model.py and historical patch and bundle files. Preserve deployment secrets and databases.
