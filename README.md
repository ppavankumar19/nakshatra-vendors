# Nakshatra Vendor Directory Platform

## Overview

Nakshatra Vendor Directory Platform is a real-data vendor contact aggregator for Andhra Pradesh & Telangana. It scrapes actual business listings from the web, stores vendor name, phone number, and city, and lets you download filtered contact lists as Excel sheets for telemarketing.

The platform covers 12 cities across AP & Telangana, 17 business categories, and scrapes live data from Sulekha, IndiaMART, and Yellow Pages India.

This phase does not include subscriptions, payments, promoter codes, customer accounts, or lead management.

## Goals

- Scrape real vendor data (name, phone, city) from Andhra Pradesh & Telangana.
- Organize vendors into 17 business categories across 12 cities.
- Provide searchable, filterable vendor listings.
- Enable Excel download of any filtered vendor list for telemarketing.
- Support future expansion into subscriptions and lead generation.

## Business Categories

- Astrology & Vaasthu
- Purohith
- Function Halls
- Catering
- Printing Press
- Photography & Videography
- Tent House & DJ
- Beauty Parlour
- Boutique
- Flower Decor
- Mehendi
- Pooja Stores
- Event Managers
- Tours & Travels
- Skill Hub
- Singers & Musicians
- Classical Dance

## Core Features (Phase 1)

### Vendor Data
- Stores: company name, phone number, city/location, category
- Clickable phone numbers (tap-to-call on mobile)
- Clickable locations (opens Google Maps)

### Category Browsing
- 17 business categories with live vendor counts
- Click any category → see all vendors in it + download Excel

### Search & Filters
- Search by keyword (name or location)
- Filter by category dropdown
- Filter by city/location text
- Paginated results (20 per page)

### Excel Download
- Download any filtered list as `.xlsx`
- Columns: Company Name, Phone, Location, Category, Added Date
- Available on both Category page and Search page
- Endpoint: `GET /api/vendors/export?category=&keyword=&location=`

### Web Scraper (Real Data)
- Scrapes live vendor listings from Sulekha (primary) → IndiaMART → Yellow Pages India (fallback)
- Target: **12 cities** across Andhra Pradesh & Telangana
- **Andhra Pradesh**: Vijayawada, Visakhapatnam, Guntur, Tirupati, Rajahmundry, Nellore, Kurnool
- **Telangana**: Hyderabad, Secunderabad, Warangal, Karimnagar, Khammam
- Rate-limited (3–6 second delays) with rotating User-Agents
- Deduplicates by vendor name to avoid duplicate entries
- Control via Scraper panel at `/scraper` (start, stop, live progress)

## Technology Stack

### Frontend

- React 19 (Vite 8)
- TypeScript 6
- Tailwind CSS v4
- React Router 7
- Google Fonts (Inter + Playfair Display)

### Backend

- FastAPI
- Python 3.12

### Database

- SQLite (development, default)
- PostgreSQL (production)

### ORM

- SQLAlchemy

### Web Scraping

- httpx (async HTTP client)
- BeautifulSoup4 + lxml (HTML parsing)

### Future Components

- Redis
- Celery
- Elasticsearch
- Payment Gateway
- Notification Services

## Project Structure

```
backend/
  app/
    main.py              # FastAPI app (serves API + frontend)
    database.py          # SQLAlchemy engine & session
    models.py            # ORM models
    schemas.py           # Pydantic schemas
    seed.py              # Seed data (17 categories, 100 services, 124 vendors)
    routes/
      categories.py      # Category endpoints
      services.py        # Service endpoints
      vendors.py         # Vendor endpoints
      scraper.py         # Scraper control endpoints
    scraper/
      __init__.py
      engine.py          # Scraper orchestrator & DB saving
      sources.py         # Sulekha, IndiaMART, YellowPages parsers
      config.py          # Cities, search mappings, user agents
  requirements.txt

frontend/
  src/
    App.tsx              # React Router setup
    main.tsx             # Entry point
    index.css            # Tailwind v4 theme (colors, fonts)
    pages/
      Home.tsx           # Hero, stats, category grid
      Category.tsx       # Services in a category
      Service.tsx        # Vendors for a service
      VendorDetail.tsx   # Vendor info, contact, services
      Search.tsx         # Search with pagination
      Scraper.tsx        # Scraper control panel
    components/
      Layout.tsx         # Header (sticky, mobile menu), footer
      SearchBar.tsx      # Search input with URL sync
      VendorCard.tsx     # Vendor card with phone & location
      Breadcrumb.tsx     # Navigation breadcrumbs
      LocationLink.tsx   # Google Maps link component
    lib/
      api.ts             # API client functions
      types.ts           # TypeScript interfaces
  dist/                  # Built static files (served by FastAPI)
```

## Getting Started

### First-Time Setup

```bash
# Install backend dependencies
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install and build frontend
cd ../frontend
npm install
npm run build

# Seed sample data
cd ../backend
source venv/bin/activate
python -m app.seed
```

### Run (Single Command)

```bash
cd frontend && npm run build && cd ../backend && source venv/bin/activate && uvicorn app.main:app
```

Everything is available at http://localhost:8000:
- Frontend: http://localhost:8000
- Scraper Panel: http://localhost:8000/scraper
- API docs: http://localhost:8000/docs

### Development Mode (Hot Reload)

```bash
# Terminal 1 - Backend
cd backend && source venv/bin/activate && uvicorn app.main:app --reload

# Terminal 2 - Frontend (proxies /api to backend)
cd frontend && npm run dev
```

Frontend dev server runs at http://localhost:5173.

### Database

Uses SQLite by default (no setup needed). DB file: `backend/nakshatra.db`.

For PostgreSQL in production, set the `DATABASE_URL` environment variable:

```bash
export DATABASE_URL="postgresql://postgres:password@localhost/nakshatra"
```

## API Endpoints

| Method | Endpoint                                        | Description                          |
| ------ | ----------------------------------------------- | ------------------------------------ |
| GET    | `/api/health`                                   | Health check                         |
| GET    | `/api/stats`                                    | Vendor/category/city counts          |
| GET    | `/api/categories`                               | All categories with vendor counts    |
| GET    | `/api/categories/{slug}`                        | Category detail with vendor count    |
| GET    | `/api/vendors?category=&keyword=&location=&page=` | Search/filter vendors (paginated)  |
| GET    | `/api/vendors/export?category=&keyword=&location=` | Download Excel (.xlsx)            |
| GET    | `/api/scraper/status`                           | Scraper progress & stats             |
| POST   | `/api/scraper/start`                            | Start scraping real data             |
| POST   | `/api/scraper/stop`                             | Stop scraping                        |

## Future Roadmap

### Phase 2

- Vendor Registration
- Vendor Approval Workflow
- Admin Dashboard

### Phase 3

- Subscription Management
- Promoter Code System
- Payment Integration

### Phase 4

- Customer Enquiries
- Lead Management
- WhatsApp Integration
- Analytics Dashboard

### Phase 5

- AI-Based Vendor Recommendations
- Smart Search
- Location-Based Ranking

## Success Criteria

A user should be able to:

1. Select a business category.
2. Select a service.
3. View all matching vendors.
4. Access vendor details (phone, location on maps).
5. Search vendors by keyword with paginated results.
6. Scrape real vendor data to grow the directory.

The platform should support thousands of vendors and hundreds of services efficiently.
