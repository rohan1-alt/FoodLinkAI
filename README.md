<div align="center">

# 🍽️ FoodLinkAI

**Plan a food donation before closing. Verify the pickup when it happens.**

[![FoodLinkAI checks](https://github.com/rohan1-alt/FoodLinkAI/actions/workflows/check.yml/badge.svg)](https://github.com/rohan1-alt/FoodLinkAI/actions/workflows/check.yml)
![Python](https://img.shields.io/badge/Python-3.12-285577?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-006D62?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-162B36?logo=react&logoColor=61DAFB)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F4A942?logo=scikitlearn&logoColor=172B36)
[![MIT](https://img.shields.io/badge/License-MIT-08775D)](LICENSE)

**[Open the app](https://food-link-ai-ten.vercel.app/) · [Explore the API](https://foodlinkai-afyz.onrender.com/docs) · [Read the study](research/Paper.pdf)**

[Try it locally](#quick-start) · [Research results](#research-results) · [Developer guide](#developer-guide)

</div>

## 🌐 Live Demo

<div align="center">

[![Live Demo](https://img.shields.io/badge/🚀_Live_Demo-Vercel-black?style=for-the-badge&logo=vercel)](https://food-link-ai-ten.vercel.app)
[![API Docs](https://img.shields.io/badge/API_Documentation-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://foodlinkai-afyz.onrender.com/docs)
[![Dataset](https://img.shields.io/badge/Dataset-Kaggle-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)](https://www.kaggle.com/datasets/matthieugimbert/french-bakery-daily-sales)

</div>

| Resource | Link |
|----------|------|
| 🌍 Live Web Application | [Launch FoodLinkAI](https://food-link-ai-ten.vercel.app) |
| ⚡ Backend API | [Render Backend](https://foodlinkai-afyz.onrender.com) |
| 📚 Interactive API Documentation | [Swagger UI](https://foodlinkai-afyz.onrender.com/docs) |
| 🩺 API Health Check | [Check Server Status](https://foodlinkai-afyz.onrender.com/health) |
| 📊 Impact Dashboard | [View Impact](https://food-link-ai-ten.vercel.app/impact) |
| 🗃️ Original Dataset | [Kaggle Dataset](https://www.kaggle.com/datasets/matthieugimbert/french-bakery-daily-sales) |
| 📄 Research Paper Draft | [Read Paper](research/Paper.pdf) |
| 🧠 Trained ML Model | [View Model](ai/models/basket.joblib) |
| 📈 Performance Metrics | [View Results](research/metrics.json) |
| 🔬 Training Pipeline | [View Training Code](research/train.py) |
| 📁 Processed Dataset | [View Dataset](research/daily.csv) |
| 📋 Model Predictions | [View Predictions](research/predictions.csv) |

> [!NOTE]
> The backend is hosted on Render and may take approximately
> 30–50 seconds to respond after periods of inactivity.
> Please allow the server to wake up before retrying.

---

## ☁️ Deployment Architecture

| Component | Technology | Hosting |
|-----------|------------|---------|
| Frontend | React + Vite + Tailwind CSS | [Vercel](https://vercel.com) |
| Backend | Python + FastAPI | [Render](https://render.com) |
| Database | PostgreSQL | [Neon](https://neon.tech) |
| Machine Learning | Scikit-learn | Backend inference |
| Authentication | OAuth2 + JWT | FastAPI |
| API Documentation | Swagger UI | [API Docs](https://foodlinkai-afyz.onrender.com/docs) |
| Version Control | Git | [GitHub](https://github.com/rohan1-alt/FoodLinkAI) |
| CI/CD | GitHub Actions | [Workflows](https://github.com/rohan1-alt/FoodLinkAI/actions) |

---

## 📊 Research Dataset

FoodLinkAI uses real-world bakery transaction data to train
and evaluate machine learning models for demand forecasting
and surplus food reservation.

| Attribute | Details |
|-----------|---------|
| Dataset | French Bakery Daily Sales |
| Author | Matthieu Gimbert |
| Source | [Kaggle](https://www.kaggle.com/datasets/matthieugimbert/french-bakery-daily-sales) |
| Original Records | 234,005 |
| Trading Days | 600 |
| Data Period | January 2021 – September 2022 |
| Training Set | 60% |
| Calibration Set | 20% |
| Testing Set | 20% |
| Models | Random Forest and Gradient Boosting |

Real-world sales records are used for model training and
evaluation. Donation inventory scenarios are simulated
to study potential improvements in food redistribution.

---
---

## 🥖 At 4 pm, a bakery has 100 loaves left

A nearby NGO needs at least 10 loaves to justify sending a driver. The bakery still has customers to serve. How much bread can it reasonably offer now?

FoodLinkAI uses sales recorded before 4 pm to estimate what customers will buy later. It adds a buffer based on past forecast errors so the donor can see how much an early promise might cost.

| Expected evening sales | Keep for customers | Provisional offer |
|:---:|:---:|:---:|
| **38.6 loaves** | **67 loaves** | **33 loaves** |
| Model forecast | Forecast plus a buffer, rounded up | 100 in stock − 67 reserved |

The planner also shows **28 loaves on standby**. Those loaves are already inside the 67 reserved. If customers buy only 45, the bakery has 55 left and can offer up to 22 more after checking the food.

> [!NOTE]
> These are demo inputs. The planner gives the donor an estimate. It never posts a listing, books a driver or determines food safety. The donor confirms the final quantity in kilograms.

## 🤝 From forecast to handoff

```mermaid
flowchart TD
    A["Donor enters sales and stock"] --> B["Estimate evening sales and reserve"]
    B --> C{"Enough for a pickup?"}
    C -->|Yes| D["Discuss a provisional quantity"]
    C -->|No| E["Wait for the closing count"]
    D --> F["Donor checks and weighs eligible food"]
    E --> F
    F --> G["Post a listing with location and expiry"]
    G --> H["NGO or volunteer claims the pickup"]
    H --> I["Verify the donor code and record the weight"]
    style B fill:#d1fae5,stroke:#047857,color:#064e3b
    style I fill:#d1fae5,stroke:#047857,color:#064e3b
```

| Who | What they can do |
|---|---|
| **Donors** | Estimate a bread basket, post weighed food, review suggested recipients and show the pickup code. |
| **NGOs and volunteers** | Browse available donations, claim food, order pending stops and enter the donor’s code at handoff. |
| **Community** | View completed pickups and recorded kilograms on the impact dashboard. Meal and carbon equivalents are illustrative estimates. |

The bakery planner is specific to three bread types. Other food donors can use the listing and pickup workflow directly.

## Research results

### Can a flexible basket support more pickups?

An NGO may accept any mix of traditional baguettes, baguettes and banettes. When one type sells faster than expected, another may sell slower. We tested whether adding one buffer to the combined forecast leaves more food available than adding a separate buffer to each product.

**The controlled comparison held the three product models fixed.** In a replay with 80 loaves at 4 pm and a 10-loaf pickup minimum, joint calibration increased qualifying dates from **21 to 56** out of 120.

| Policy | Qualifying dates | Dates with a shortfall among qualifying offers | Loaves pledged |
|---|---:|---:|---:|
| Separate buffer per bread type | 21 | 0 | 711 |
| One buffer on the sum of forecasts | 56 | 0 | 1,506 |
| Direct forecast of total sales **(app)** | 55 | 0 | 1,476 |
| Direct forest forecast without a buffer | 104 | 45 | 4,452 |

A shortfall means fewer loaves remained than the donor provisionally offered. At 60 assumed loaves, both the separate and joint policies qualified on 17 dates. The benefit depends on inventory and whether the recipient accepts substitutions.

> [!IMPORTANT]
> **The sales are real. The inventory and pickup decisions are simulated.** The study does not measure actual food waste prevented, trips completed or meals delivered.

### How well did the forecasts perform?

We aggregated **234,005 transaction lines** from [French Bakery Daily Sales](https://www.kaggle.com/datasets/matthieugimbert/french-bakery-daily-sales) into **600 trading dates** at one bakery. The earliest 360 dates trained the models, the next 120 calibrated the buffers, and the final 120 tested performance.

| Model | Mean absolute error ↓ | R² | Dates when the reserve covered sales | Mean reserve |
|---|---:|---:|---:|---:|
| Weekday median | 18.31 loaves | 0.137 | 78.33% | 56.58 |
| Gradient boosting | **11.68 loaves** | **0.659** | 91.67% | 63.88 |
| Random forest | 12.58 loaves | 0.557 | **97.50%** | 72.18 |

Gradient boosting reduced average error by **36.2%** against the weekday median. The app uses the more conservative random forest. Its reserve covered observed evening sales on 117 of 120 dates, at the cost of holding back more bread. This choice needs validation at another bakery.

<details>
<summary><strong>What does the 95.83% accuracy mean?</strong></summary>

A separate classifier predicted whether any of the three breads would sell from 4 pm onward. It correctly classified 115 of 120 dates. A weekday rule tied it. All recorded Sundays had zero evening sales.

For the harder question of whether at least 40 loaves sold, forest accuracy was 73.33% versus 45.00% for the weekday rule. The planner predicts a quantity, so the most relevant measures are error in loaves and reserve coverage.

</details>

[Study PDF](research/Paper.pdf) · [Editable paper](research/Paper.tex) · [Daily data](research/daily.csv) · [Test predictions](research/predictions.csv) · [All metrics](research/metrics.json)

## Quick start

Install **Python 3.12**, **Node.js 24** with npm, and Git. The trained model is included. A fresh clone needs a frontend build once.

```sh
git clone https://github.com/rohan1-alt/FoodLinkAI.git
cd FoodLinkAI
npm --prefix frontend ci
npm --prefix frontend run build
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe start.py
```

<details>
<summary><strong>macOS and Linux</strong></summary>

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python start.py
```

</details>

Open **[FoodLinkAI](http://127.0.0.1:8000)** or [local Swagger docs](http://127.0.0.1:8000/docs). On a fresh installation the launcher creates a private `.env` secret and uses SQLite in `dev.db`. Keep both files out of Git.

### Try the full workflow in two browser profiles

1. Register a **donor**, open **Bakery planner** and select **Estimate basket**. The default example should show 33 provisional loaves.
2. Change the pickup minimum from 10 to 40 and recalculate. The planner should suggest waiting for a recount.
3. Create a separate test listing for **5 kg** with a fictional pickup location and future expiry. Keep the donor code private.
4. In the second browser profile, register a **volunteer**, set a location, claim the listing and review the route.
5. Enter the donor code to complete the handoff. Check the [local impact dashboard](http://127.0.0.1:8000/impact) for the change in recorded weight.

## Developer guide

| Component | Implementation |
|---|---|
| [Web interface](frontend/src) | React, Vite and Tailwind CSS with role-specific dashboards |
| [Backend](app/main.py) | FastAPI, Pydantic, SQLAlchemy, SQLite locally and PostgreSQL support |
| [Basket planner](ai/planner.py) | Random forest regression and a one-sided buffer calibrated on past errors |
| [Recipient matching](ai/matching.py) | Weighted proximity and claim history, with more emphasis on distance for urgent listings |
| [Route ordering](ai/routing.py) | Nearest neighbour and 2-opt using geographic distance, without live traffic |
| [Pickup verification](app/routers/donations.py) | Claimant, code, status and expiry checks before completion |

<details>
<summary><strong>API reference</strong></summary>

All routes below use the `/api/v1` prefix. Sign in with the OAuth2 form and supply the returned bearer token on protected routes.

| Method | Route | Purpose |
|---|---|---|
| POST | `/auth/signup` | Create a donor, NGO or volunteer account |
| POST | `/auth/login` | Exchange credentials for a token |
| POST | `/ai/basket` | Estimate the provisional basket for a donor |
| GET / POST | `/donations/` | Browse active listings or post food |
| GET | `/donations/my-donations` | Retrieve the donor’s listings and codes |
| GET | `/ai/donations/{id}/matches` | Rank recipients for the posting donor |
| PATCH | `/donations/{id}/claim` | Claim available food |
| GET | `/ai/routes/optimize` | Order pending pickups |
| PATCH | `/donations/{id}/complete` | Verify the pickup code |
| GET | `/ai/impact` | Read aggregate pickup statistics |

</details>

<details>
<summary><strong>Run tests and reproduce the study</strong></summary>

With the virtual environment activated, run these commands in the repository root.

```sh
python -m pytest -q
npm --prefix frontend run lint
python -m research.train
python -m pytest -q
```

Training reads [daily.csv](research/daily.csv) and replaces `ai/models/basket.joblib`, `research/metrics.json` and `research/predictions.csv`. Restart the API to load the new model. Only load model files from trusted sources.

To rebuild the daily table, obtain the original CSV from the [credited mirror](NOTICE.md) and run `python research/prepare.py "Bakery sales.csv"` before training. The [preparation script](research/prepare.py) counts positive quantities before and from 16:00 for each bread type.

</details>

<details>
<summary><strong>Development and deployment</strong></summary>

For frontend development, keep the Python server running and use `npm --prefix frontend run dev` in another terminal.

| Setting | Purpose |
|---|---|
| `VITE_API_URL` | Set at frontend build time for a separate backend, for example `https://foodlinkai-afyz.onrender.com/api/v1`. Production defaults to `/api/v1` on the same origin. |
| `DATABASE_URL` | Configure the hosted database. The local default is SQLite. |
| `SECRET_KEY` | Use a private random signing key of at least 32 characters. |
| `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` | Optional claim alerts to one configured chat. |

For Vercel, use `frontend` as the project root and `dist` as the output directory. For a separate Python service, install `requirements.txt` from the repository root and run `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Allow the frontend origin in [app/main.py](app/main.py) and check `/health`.

</details>

## Responsible use

Use fictional details for demonstrations. Signed-in users can see pickup coordinates and the leaderboard displays names. Before a public pilot, review account verification, location visibility, data retention, rate limits and database recovery. A pickup code records a handoff. Food suitability and recipient restrictions still require human checks.

## License and acknowledgements

Project code is available under the [MIT License](LICENSE). See [data credits and terms](NOTICE.md) and [third-party notices](frontend/THIRD_PARTY.txt) before redistributing the research data or model.
