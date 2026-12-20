# Sales Insights Dashboard

A full-stack sales analytics dashboard: upload a sales CSV, and it shows totals, a monthly trend and region-wise sales as charts, with the total also converted to INR through a separate Node.js currency service. Built with Django REST + JWT on the backend, an Express currency service, and a vanilla HTML/CSS/JavaScript frontend with Chart.js.

## Architecture / Flow

```
User (Browser, frontend/index.html)
   |  1. Login        -> Django      POST /api/token/              (JWT access + refresh)
   |  2. Upload CSV   -> Django      POST /api/upload/             (pandas clean + store)
   |  3. Analysis     -> Django      GET  /api/analysis/summary/   (totals)
   |                                GET  /api/analysis/monthly/   (monthly trend)
   |                                GET  /api/analysis/regions/   (region-wise totals)
   |  4. Currency     -> Django      GET  /api/analysis/converted/?to=INR
   |                      -> Node    GET  /convert?amount=...&from=USD&to=INR  (Frankfurter rates, 1-hour cache)
   v
Dashboard (Chart.js line + bar charts)
```

Each user only sees their own data: every query is filtered by `uploaded_by=request.user`. If the currency service is down, `/api/analysis/converted/` returns `503` and the dashboard shows "Unavailable" for the INR total instead of failing.

## Tech Stack

- Backend: Django, Django REST Framework, SimpleJWT, django-cors-headers, pandas
- Currency Service: Node.js, Express, Axios, Frankfurter API (key-less, rates cached for 1 hour)
- Frontend: HTML, CSS, vanilla JavaScript, Chart.js 4
- Testing: pytest + pytest-django (backend), Jest + Supertest (currency service)

## Project Structure

```
sales-insights-dashboard/
|-- README.md
|-- .gitignore
|-- backend/
|   |-- manage.py
|   |-- requirements.txt
|   |-- pytest.ini
|   |-- sample_sales.csv
|   |-- config/               # Django settings, urls, wsgi/asgi
|   `-- sales/                # Django app: model, CSV services, views, urls, tests, migrations
|-- currency-service/
|   |-- package.json
|   |-- package-lock.json
|   |-- src/                  # app.js (Express), server.js, rateService.js (cache + Frankfurter)
|   `-- tests/                # app.test.js (Jest + Supertest, rateService mocked)
`-- frontend/
    |-- index.html
    |-- style.css
    `-- app.js
```

## Setup

You need Python 3.10+ and Node.js 18+.

### 1. Backend (Django, port 8000)

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### 2. Currency Service (Node.js, port 4000)

```bash
cd currency-service
npm install
npm run dev                     # or: npm start
```

Quick check: open http://localhost:4000/health — it should return `{"status":"ok"}`.

### 3. Frontend (port 5500)

Serve the `frontend/` folder over HTTP so the CORS origins match. With VS Code, use the Live Server extension on `frontend/index.html` (it serves on port 5500). Without VS Code:

```bash
cd frontend
python -m http.server 5500
```

Then open http://localhost:5500, log in with the user you created in step 1, and upload `backend/sample_sales.csv` to try it.

## API Endpoints

Backend (Django, `http://127.0.0.1:8000`):

| Method | Path | Description |
|---|---|---|
| POST | `/api/token/` | Login, returns JWT access + refresh tokens |
| POST | `/api/token/refresh/` | Refresh an expired access token |
| POST | `/api/upload/` | Upload a sales CSV (`.csv` only, max 5 MB); cleans and stores rows |
| GET | `/api/sales/` | List the logged-in user's sales |
| GET | `/api/analysis/summary/` | Total sales amount and order count |
| GET | `/api/analysis/monthly/` | Total sales per month |
| GET | `/api/analysis/regions/` | Total sales per region |
| GET | `/api/analysis/converted/?to=INR` | USD total converted via the Node currency service |

All endpoints except token login require `Authorization: Bearer <access token>`. CSV columns required: `date,region,product,quantity,amount,currency`. Rows with invalid dates, non-positive quantities or negative amounts are dropped during cleaning.

Currency service (Node.js, `http://localhost:4000`):

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/rates?base=USD` | Live rates for a base currency (cached 1 hour) |
| GET | `/convert?amount=100&from=USD&to=INR` | Convert an amount between currencies |

## Tests

- Backend: `cd backend && pytest` — **5 passed** (CSV upload valid/invalid/missing-column, summary totals, auth required). The test credentials used in the tests are a fictional fixture only; no real account uses them.
- Currency service: `cd currency-service && npm test` — **3 passed** (health check, mocked convert, invalid-amount rejection).

Verified end-to-end with both servers running locally: login, upload of `sample_sales.csv` (5 rows), then summary returned total sales 9451.0 across 5 orders; monthly totals 2026-01: 4200.5, 2026-02: 4051.5, 2026-03: 1199.0; region totals South 4199.0, West 3601.5, North 1650.5; and the converted endpoint returned 9451 USD = 872421.81 INR at a live Frankfurter rate of 92.31.

## Security Notes

- JWT authentication (SimpleJWT) with `IsAuthenticated` on every API view, plus DRF throttling (anon 20/min, user 200/min).
- Per-user data isolation via `uploaded_by` filtering.
- Uploads restricted to `.csv` files up to 5 MB, validated and cleaned with pandas before saving.
- CORS allows only the local frontend origins (localhost:5500).
- No secrets in the repo: `.env`, the virtual environment, `node_modules/` and the local database are gitignored. For production set `DEBUG = False`, provide `DJANGO_SECRET_KEY` via the environment, and set `ALLOWED_HOSTS`.

## Team Roles

- Member 1: Backend (Django) — models, CSV upload/cleaning, analysis APIs, JWT
- Member 2: Currency Service (Node.js) — Express service, rate cache, Django integration, Jest tests
- Member 3: Frontend — HTML/CSS/JavaScript, Chart.js charts, fetch calls
