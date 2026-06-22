# Nakshatra Vendor Directory Platform

## Functional & Technical Specifications

# 1. Scope

Phase 1 focuses on vendor discovery and automated data collection.

Out of Scope:

- Vendor subscriptions
- Payments
- Promoter codes
- Customer registration
- Lead generation
- Notifications

# 2. User Roles

## Visitor

The only user role in Phase 1.

Capabilities:

- View categories with vendor/service counts
- View services with vendor counts
- Search vendors by keyword
- Filter vendors by service, category, location
- View vendor details with clickable phone and map links
- Start/stop/monitor web scraper

No authentication required.

# 3. Business Requirements

## BR-001

System shall maintain business categories (17 categories).

Examples: Catering, Photography, Tours & Travels, Astrology & Vaasthu, Purohith, Function Halls, etc.

## BR-002

System shall maintain services under each category (100 services total).

Example:

Category: Catering

Services: Corporate Catering, Veg Catering, Non-Veg Catering, Brahmin Catering, Door Delivery Catering, Outdoor Catering

## BR-003

System shall maintain vendor records.

Vendor fields:

- Vendor Name
- Phone Number (clickable, tap-to-call)
- Location (clickable, opens Google Maps)
- Description
- Website
- Created At
- Associated Services

## BR-004

A vendor can belong to multiple services.

Example:

Vendor: Sri Lakshmi Catering

Services: Corporate Catering, Veg Catering, Door Delivery Catering

## BR-005

System shall allow vendor search with pagination.

Searchable fields:

- Vendor Name
- Location
- Description

Search supports pagination (default 20 per page, max 100).

## BR-006

System shall scrape vendor data from external sources.

Sources (in fallback order):

1. Sulekha (primary) - extracts name, phone, rating, reviews
2. IndiaMART (secondary)
3. Yellow Pages India (tertiary)

Target cities (12): Hyderabad, Vijayawada, Visakhapatnam, Guntur, Warangal, Tirupati, Rajahmundry, Karimnagar, Secunderabad, Nellore, Kurnool, Khammam

Scraper features:

- Rate-limited (3-6 second random delays between requests)
- User-agent rotation
- Deduplication by vendor name
- Background async execution
- Real-time progress tracking

# 4. Database Design

## business_types

| Column | Type    | Notes      |
| ------ | ------- | ---------- |
| id     | integer | PK         |
| name   | varchar | unique     |
| slug   | varchar | unique, ix |

## services

| Column           | Type    | Notes      |
| ---------------- | ------- | ---------- |
| id               | integer | PK         |
| business_type_id | integer | FK         |
| name             | varchar |            |
| slug             | varchar | unique, ix |

## vendors

| Column      | Type      | Notes |
| ----------- | --------- | ----- |
| id          | integer   | PK    |
| name        | varchar   |       |
| phone       | varchar   |       |
| location    | varchar   |       |
| description | text      |       |
| website     | varchar   |       |
| created_at  | timestamp | auto  |

## vendor_services

| Column     | Type    | Notes                  |
| ---------- | ------- | ---------------------- |
| id         | integer | PK                     |
| vendor_id  | integer | FK                     |
| service_id | integer | FK                     |
|            |         | unique(vendor, service) |

# 5. API Requirements

## Categories

- `GET /api/categories` - Returns all categories with service_count and vendor_count.
- `GET /api/categories/{slug}` - Returns category details with services and vendor counts per service.

## Services

- `GET /api/services` - Returns all services.
- `GET /api/services/{slug}` - Returns service details with vendor list.

## Vendors

- `GET /api/vendors` - Returns paginated vendor list.
- `GET /api/vendors/{id}` - Returns vendor details with services (grouped by category).
- `GET /api/vendors/search?keyword=&location=&category=&service=&page=&page_size=` - Search vendors.

## Scraper

- `GET /api/scraper/status` - Returns scraper state, progress, counts, errors.
- `POST /api/scraper/start` - Starts background scraping (optional body: cities, categories).
- `POST /api/scraper/stop` - Gracefully stops the scraper.

## Utility

- `GET /api/health` - Health check.
- `GET /api/stats` - Total vendors, categories, services, cities.

# 6. Frontend Pages

## Home Page

Displays:

- Hero section with gradient background and search bar
- Stats bar (categories, services, vendors)
- Categories grid with icons and vendor counts

## Category Page

Displays:

- Breadcrumb navigation
- Category name
- Services list with vendor counts per service

## Service Page

Displays:

- Breadcrumb navigation (Home > Category > Service)
- Category badge
- Vendor cards with phone and location links

## Vendor Details Page

Displays:

- Vendor name, description
- Contact cards: phone (tap-to-call), location (Google Maps link), website
- Services offered grouped by business type category

## Search Page

Displays:

- Search bar (synced with URL params)
- Result count
- Vendor cards grid
- Pagination (prev/next, page numbers with ellipsis)

## Scraper Page

Displays:

- Start/Stop controls
- Status badge (idle, running, stopping, completed, stopped, error)
- Progress bar
- Stats: tasks completed, vendors found/saved/skipped
- Timestamps (started, finished)
- Error log

# 7. UI/UX

## Theme

- Color: Warm saffron/orange primary, gold accent, cream backgrounds
- Fonts: Inter (body), Playfair Display (headings) via Google Fonts
- Tailwind CSS v4 with custom `@theme` configuration

## Responsive Design

- Mobile-first with hamburger menu
- Responsive grids (1-col mobile, 2-3 col tablet, 4-5 col desktop)
- Sticky header with backdrop blur
- Touch-friendly tap targets

## Interactive Features

- Phone numbers: clickable `tel:` links
- Locations: open Google Maps in new tab
- Websites: open in new tab with external link indicator
- Search bar: syncs input with URL `?keyword=` param
- Scraper panel: auto-polls status every 2 seconds while running

# 8. Non-Functional Requirements

## Performance

- Response time < 500ms
- Support 10,000+ vendors

## Availability

- 99% uptime target

## Security

- Parameterized SQL queries (SQLAlchemy ORM)
- Input validation (Pydantic schemas)
- Unknown /api/ paths return 404 JSON (not frontend HTML)

## Scalability

- Database supports future subscription module
- Database supports future customer enquiry module
- Scraper architecture supports adding new sources

# 9. Future Enhancements

Phase 2: Vendor Registration, Admin Approval

Phase 3: Subscription Plans, Promoter Codes, Payment Gateway

Phase 4: Customer Enquiries, Lead Tracking, Vendor Dashboard

Phase 5: AI-Based Vendor Recommendations, Smart Search, Location-Based Ranking
