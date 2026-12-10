# Farmer / Agriculture Management System

A Django-based college mini project covering 12 modules for farmers and admins.

## Modules
| Module | What it does |
|---|---|
| 👨‍🌾 Farmer Management | Registration, login, profile, multi-farm land details |
| 🌱 Crop Management | Crop catalog, sowing/harvest planning & tracking, history |
| 🌦️ Weather | Live/demo weather per farm (OpenWeatherMap), auto alerts |
| 🦠 Disease Detection | Disease database + AI image-based detection (pluggable model) |
| 💧 Irrigation | Schedules, logs, history |
| 💰 Market | Market-wise prices, comparison, trend view |
| 🛒 Sales | Buyers, sale records, PDF invoices |
| 📊 Analytics | Yield, revenue, expenses, profit/loss |
| 🤖 AI Farmer Assistant | Q&A chat (pluggable to Claude/any LLM API) |
| 🔔 Alerts | Unified notification center |
| 📈 Farmer Dashboard | Personalized stats |
| 🛠️ Admin Dashboard | Org-wide stats (staff only) |
| 📄 Reports | PDF and Excel/CSV exports |

## Quick Start

```bash
# 1. Create & activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run migrations
python manage.py makemigrations
python manage.py migrate

# 4. Create an admin/superuser account
python manage.py createsuperuser

# 5. (Optional but recommended) Seed demo crop/disease/market data
python manage.py seed_demo_data

# 6. Run the server
python manage.py runserver
```

Visit **http://127.0.0.1:8000/** — register a farmer account, or log into
**http://127.0.0.1:8000/admin/** with your superuser to manage everything.

## Folder Structure

```
farmmgmt/
├── manage.py
├── requirements.txt
├── db.sqlite3                  # created after migrate
├── farmmgmt/                   # project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py / asgi.py
├── apps/
│   ├── farmers/                # Farmer Management (custom user model)
│   ├── crops/                  # Crop Management
│   ├── weather/                # Weather + alerts
│   ├── disease/                # AI Disease Detection
│   │   └── ml_service.py       # <-- plug in your trained model here
│   ├── irrigation/             # Irrigation
│   ├── market/                 # Market Prices
│   ├── sales/                  # Sales + Invoices
│   ├── analytics/              # Yield/Revenue/Profit analytics
│   ├── assistant/              # AI Farmer Assistant
│   │   └── ai_service.py       # <-- plug in your LLM API key here
│   ├── alerts/                 # Notification center
│   ├── dashboard/              # Farmer + Admin dashboards
│   └── reports/                # PDF/Excel report generation
├── templates/                  # base.html + shared includes
└── static/css/style.css
```

## Turning on the AI features

Both AI features run in **demo mode by default** so the whole app works
end-to-end for a viva/demo with zero API keys or GPU needed.

**AI Disease Detection** (`apps/disease/ml_service.py`)
- Train (or download) a CNN on the PlantVillage dataset, export as
  `crop_disease_model.h5`, place it in `apps/disease/ml_models/`.
- Set `USE_DEMO_MODE = False` in `ml_service.py`.
- `pip install tensorflow`

**AI Farmer Assistant** (`apps/assistant/ai_service.py`)
- Set the `AI_ASSISTANT_API_KEY` environment variable (or edit
  `settings.py` directly) with an Anthropic API key.
- Works out of the box via `requests` — no extra SDK needed.

**Weather** (`apps/weather/services.py`)
- Set `WEATHER_API_KEY` with a free OpenWeatherMap key, and give each
  Farm a latitude/longitude (via the admin panel or Farm edit form).

## Notes for your project report
- Custom Django user model (`Farmer`) extends `AbstractUser` — this is
  what makes "Farmer Management" double as the authentication system.
- `apps/alerts/models.py` has a `notify()` helper other apps can call to
  push into the unified notification center — wire it into weather/
  disease/market signals as an easy way to extend the project.
- SQLite is used by default for zero-config setup; switch
  `DATABASES` in `settings.py` to Postgres/MySQL for production use.
- This is intentionally a clean, working **skeleton with real CRUD,
  real auth, and real report generation** — the two "AI" pieces are
  wired with a clear, documented seam so you can drop in a trained
  model / API key without touching any other file.
