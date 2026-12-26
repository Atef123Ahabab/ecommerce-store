# ⚡ Luxmate — B2B/B2C Electrical Products Platform

<p align="center">
  <img src="https://img.shields.io/badge/Django-6.1-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django" />
  <img src="https://img.shields.io/badge/DRF-3.18-A30000?style=for-the-badge&logo=django&logoColor=white" alt="Django REST Framework" />
  <img src="https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React" />
  <img src="https://img.shields.io/badge/Vite-4.5-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/MUI-5-007FFF?style=for-the-badge&logo=mui&logoColor=white" alt="Material UI" />
  <img src="https://img.shields.io/badge/PostgreSQL-Ready-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Cloudinary-Media-3448C5?style=for-the-badge&logo=cloudinary&logoColor=white" alt="Cloudinary" />
  <img src="https://img.shields.io/badge/Stripe-Payments-635BFF?style=for-the-badge&logo=stripe&logoColor=white" alt="Stripe" />
  <img src="https://img.shields.io/badge/Gemini-AI-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Gemini" />
  <img src="https://img.shields.io/badge/Redis-Celery-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Celery" />
  <img src="https://img.shields.io/badge/pgvector-Vector-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="pgvector" />
</p>

<p align="center">
  <strong>A Full-Stack, Multi-Role Electrical Products Catalogue & Commerce Platform</strong>
</p>

Luxmate is a full-stack B2B/B2C electrical products catalogue and commerce platform designed for manufacturers, distributors, dealers, sellers, sales representatives, and retail customers.

It provides a centralised product catalogue with category management, product variants, dynamic technical specifications, dealer pricing, product moderation, bulk imports, media uploads, and payment integration.

**Technology:** Django 6.1 + Django REST Framework on the backend, with React 18 + Vite + Material UI on the frontend.

---

## 📌 Table of Contents

1. Project Overview
2. Key Features
3. Technology Stack
4. System Architecture
5. Project Structure
6. Database Design
7. Getting Started
8. Environment Configuration
9. Database Setup
10. User Roles and Permissions
11. API Documentation
12. Product Catalog API
13. Bulk Import
14. Stripe Webhook Testing
15. Application Pages
16. Verification Checklist
17. Security Considerations
18. Implemented vs. Planned
19. Deployment
20. Future Improvements
21. AI Layer Implementation Status
22. License

---

## 🚀 Project Overview

Traditional e-commerce platforms often use generic product structures. Luxmate focuses on the requirements of an electrical-products business.

The platform supports:

- Multi-level product categories.
- Product variants such as wattage, voltage, colour, pole, size, and capacity.
- Dynamic technical specifications.
- Retail and dealer-specific pricing.
- Product image and PDF datasheet uploads.
- CSV and XLSX bulk product imports.
- Product approval and rejection workflows.
- Six user roles with role-based permissions.
- Dealer application and approval workflows.
- Stripe Checkout and webhook integration.
- Wishlist and product review functionality.
- A responsive React-based user interface.

### How Luxmate Works

1. A user registers on the platform.
2. The first non-superuser account is configured as an administrator, according to the project's bootstrap logic.
3. Subsequent registrations receive the customer role.
4. Sellers and authorised users submit products.
5. Submitted products enter the `PENDING` moderation state.
6. Administrators review and approve or reject submissions.
7. Approved products become available in the public catalogue.
8. Retail customers see retail prices, while eligible business users receive dealer pricing.
9. Customers can browse products, manage wishlists, submit reviews, and request quotes.
10. Payment and subscription workflows are handled through Stripe integration.

---

## ✨ Key Features

### 1. Normalised Product Catalogue

The catalogue is organised around the following models:

| Model | Purpose |
|---|---|
| `Category` | Hierarchical product categories |
| `Brand` | Brand information |
| `Product` | Main product information |
| `ProductVariant` | Product-specific variations and pricing |
| `ProductImage` | Product images and display order |
| `ProductSpecification` | Dynamic technical specifications |
| `Wishlist` | Saved products |
| `Review` | Customer product reviews |

Example product specifications:

- Voltage: 220V
- Wattage: 12W
- Colour: White
- CRI: 80+
- Warranty: 2 Years

### 2. Authentication and Role-Based Access

Luxmate supports JWT authentication using `djangorestframework-simplejwt`.

Supported roles:

| Role | Description |
|---|---|
| `ADMIN` | Platform administration |
| `DEALER` | Approved dealer accounts |
| `DISTRIBUTOR` | Distributor accounts |
| `SALES_REP` | Sales representative accounts |
| `SELLER` | Product submission accounts |
| `CUSTOMER` | Regular customer accounts |

Features include:

- Access and refresh tokens.
- Registration and login.
- Profile management.
- Role-based permissions.
- Administrative role management.

### 3. Dealer Pricing

Product variants support separate retail and dealer prices.

- `price`: Standard retail price.
- `dealer_price`: Optional dealer-specific price.
- `effective_price`: Price returned according to the user's role.

Eligible business roles can receive dealer pricing.

### 4. Product Management

Authenticated users can submit products through:

`POST /api/catalog/products/create/`

Product management includes:

- Product names and descriptions.
- SKU and model numbers.
- Categories and brands.
- Product features.
- Product variants.
- Multiple product images.
- Dynamic specifications.
- Warranty information.
- Datasheet and catalogue PDF references.

New submissions enter the `PENDING` state.

### 5. Product Moderation

Products use the following statuses:

| Status | Meaning |
|---|---|
| `DRAFT` | Draft product |
| `PENDING` | Awaiting administrator review |
| `APPROVED` | Approved for the public catalogue |
| `REJECTED` | Rejected by an administrator |

Administrative endpoints:

- `GET /api/catalog/admin/products/pending/`
- `PATCH /api/catalog/products/<int:pk>/moderate/`

### 6. Product Search and Filtering

The public catalogue supports filtering by:

- Product name and description.
- SKU and model number.
- Category and subcategory.
- Brand.
- Price range.
- Product variant attributes.
- Featured and new-arrival status.

### 7. Bulk Product Import

Administrators can import products using CSV or XLSX files.

The import workflow is designed to support:

- Product creation and updates.
- Category and subcategory assignment.
- Brand assignment.
- SKU handling.
- Product variant creation.
- Product pricing.
- Stock information.
- Product features.

See the Bulk Import section for the endpoint and example format.

### 8. Dealer Application Workflow

The `dealers` application manages dealer registration requests.

Application statuses:

- `PENDING`
- `APPROVED`
- `REJECTED`

Administrators can review applications and approve or reject them.

### 9. Stripe Billing

The billing application includes integration points for:

- Stripe Checkout.
- Subscription management.
- Webhook event processing.
- Orders and order items.
- Quotes.
- Invoices.

Stripe webhook signature verification is implemented. Automatic subscription-state synchronisation for `checkout.session.completed`, `customer.subscription.updated`, and `customer.subscription.deleted` is planned.

### 10. Product Images and PDF Datasheets

Cloudinary is used for external media storage.

Supported media workflows include:

- Product image uploads.
- Product datasheet uploads.
- Product catalogue PDF uploads.
- Stored secure media URLs.

### 11. Wishlist and Reviews

Customers can save products to their wishlists and submit product reviews.

The data models support:

- User-to-product wishlist relationships.
- Product ratings.
- Review titles and descriptions.
- Unique user/product relationships.

**Current limitations:**

- Duplicate wishlist additions can trigger a database `unique_together` integrity error and return HTTP 500.
- Duplicate reviews can trigger a database `unique_together` integrity error and return HTTP 500 instead of a graceful HTTP 400 response.

### 12. Frontend Design System

The frontend uses a modern electrical-commerce visual identity.

Design elements include:

- Dark navy: `#0F172A`
- Slate: `#1E293B`
- Gold: `#F4B400`
- Electric blue: `#3B82F6`
- Background: `#F8FAFC`

Typography:

- Manrope
- Inter
- Space Grotesk fallback

Motion and interface components include:

- `Reveal`
- `GlowCard`
- `ElectricBackground`
- `HoverLift`
- `SpinFan`
- `GlowDot`
- `PageTransition`

---

## 🧰 Technology Stack

| Category | Technologies |
|---|---|
| Backend | Django 6.1, Django REST Framework 3.18 |
| Authentication | SimpleJWT, Django authentication |
| Database | SQLite for development, PostgreSQL-ready configuration |
| Frontend | React 18, Vite 4.5, React Router |
| UI Framework | Material UI 5 |
| Styling | CSS, MUI Theme, GlobalStyles |
| Media Storage | Cloudinary |
| Payments | Stripe |
| Spreadsheet Import | openpyxl |
| CSV Import | Python CSV |
| HTTP Client | Axios |
| Animation | Framer Motion |
| Notifications | Notistack |
| Development | Python, Node.js, npm, Git |

---

## 🏗️ System Architecture

```text
                    LUXMATE PLATFORM
                           |
          +----------------+----------------+
          |                                 |
          v                                 v
+------------------------+       +-------------------------+
| React + Vite + MUI     |       | Django + DRF            |
| Frontend               | HTTP  | Backend API             |
|                        +------>|                         |
| Home                   |       | users                   |
| Catalogue              |       | catalog                 |
| Product Details        |       | dealers                 |
| Login / Register       |       | organizations           |
| Admin Dashboard        |       | billing                 |
| Dealer Dashboard       |       |                         |
| Wishlist               |       | JWT Authentication      |
| Upload                 |       | Role Permissions        |
+------------------------+       +------------+------------+
                                              |
                         +--------------------+-------------------+
                         |                    |                   |
                         v                    v                   v
                   +-----------+        +-------------+     +-----------+
                   | Database  |        | Cloudinary  |     | Stripe    |
                   | SQLite /  |        | Images/PDF  |     | Payments  |
                   | PostgreSQL|        | Storage     |     | Webhooks  |
                   +-----------+        +-------------+     +-----------+
```

### Request Flow

1. The user interacts with the React frontend.
2. Axios sends HTTP requests to the Django REST API.
3. Django authenticates the request where required.
4. Permission classes validate access.
5. Serializers validate and transform data.
6. Django models interact with the database.
7. External integrations handle media storage and payment processing.
8. The API returns JSON responses to the frontend.

---

## 📁 Project Structure

```text
ecommerce-store/
│
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── Procfile
│   ├── .env.example
│   │
│   ├── backend/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   │
│   ├── users/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── permissions.py
│   │   └── urls.py
│   │
│   ├── catalog/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── import_views.py
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── tests.py
│   │
│   ├── dealers/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── organizations/
│   │   ├── models.py
│   │   └── migrations/
│   │
│   ├── billing/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── ai/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── admin.py
│   │   ├── prompts.py
│   │   ├── tasks.py
│   │   ├── tests.py
│   │   ├── test_gap3.py
│   │   ├── migrations/
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   ├── chat.py
│   │   │   ├── search.py
│   │   │   ├── gap2.py
│   │   │   └── viewsets.py
│   │   ├── urls/
│   │   │   ├── __init__.py
│   │   │   └── gap2.py
│   │   └── services/
│   │       ├── gemini_client.py
│   │       ├── rag.py
│   │       ├── semantic_search.py
│   │       ├── pdf_importer.py
│   │       ├── comparator.py
│   │       └── recommender.py
│   │
│   └── products/
│       └── # Legacy application (routes commented out — superseded by catalog)
│
├── frontend/
│   ├── vite.config.js
│   ├── index.html
│   ├── package.json
│   ├── .env.example
│   │
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       │
│       ├── api/
│       │   ├── catalog.js
│       │   ├── auth.js
│       │   └── ai.js
│       │
│       ├── theme/
│       │   ├── tokens.js
│       │   ├── muiTheme.js
│       │   └── GlobalStyles.jsx
│       │
│       ├── components/
│       │   ├── Navbar.jsx
│       │   ├── Footer.jsx
│       │   ├── MobileNav.jsx
│       │   ├── SearchBar.jsx
│       │   ├── MegaMenu.jsx
│       │   ├── CompareDrawer.jsx
│       │   ├── QuickView.jsx
│       │   ├── DatasheetUpload.jsx
│       │   ├── PageTransition.jsx
│       │   └── motion/
│       │
│       └── pages/
│           ├── Home.jsx
│           ├── Catalog.jsx
│           ├── ProductDetail.jsx
│           ├── DealerDashboard.jsx
│           ├── Admin.jsx
│           ├── Upload.jsx
│           ├── Wishlist.jsx
│           ├── Login.jsx
│           ├── Register.jsx
│           ├── Profile.jsx
│           └── Billing.jsx
│
└── README.md
```

---

## 🗄️ Database Design

### Main Models

| Model | Application | Purpose |
|---|---|---|
| `User` | Django Auth | User authentication |
| `Profile` | users | User role and profile |
| `Organization` | organizations | Merchant or tenant |
| `Membership` | organizations | User-to-organization membership |
| `Category` | catalog | Hierarchical categories |
| `Brand` | catalog | Brand information |
| `Product` | catalog | Main product information |
| `ProductVariant` | catalog | Product variations and prices |
| `ProductImage` | catalog | Product image metadata |
| `ProductSpecification` | catalog | Technical specifications |
| `Wishlist` | catalog | Saved products |
| `Review` | catalog | Customer reviews |
| `DealerApplication` | dealers | Dealer applications |
| `Subscription` | billing | Subscription records |
| `Order` | billing | Customer orders |
| `OrderItem` | billing | Order line items |
| `Quote` | billing | Quote requests |
| `Invoice` | billing | Invoice records |

### Main Relationships

```text
User ─────────────── Profile
  |
  +────────────── Membership ───────── Organization
  |
  +────────────── DealerApplication
  |
  +────────────── Wishlist ───────── Product
  |
  +────────────── Review ──────────── Product
  |
  +────────────── Subscription

Category ────────── Category
   |                  (Parent/Child)
   |
   +────────────── Product
                       |
                       +──────── ProductVariant
                       |
                       +──────── ProductImage
                       |
                       +──────── ProductSpecification
```

### Important Status Fields

| Model | Supported values |
|---|---|
| `Profile.role` | `ADMIN`, `DEALER`, `DISTRIBUTOR`, `SALES_REP`, `SELLER`, `CUSTOMER` |
| `Product.status` | `DRAFT`, `PENDING`, `APPROVED`, `REJECTED` |
| `DealerApplication.status` | `PENDING`, `APPROVED`, `REJECTED` |
| `Subscription.status` | `ACTIVE`, `CANCELED`, `PAST_DUE` |
| `Order.status` | `PENDING`, `PAID`, `SHIPPED`, `DELIVERED`, `CANCELLED` |
| `Quote.status` | `PENDING`, `SENT`, `ACCEPTED`, `REJECTED` |

---

## ⚙️ Getting Started

### Prerequisites

Install the following:

- Python 3.11 or newer.
- Node.js 18 or newer.
- npm.
- Git.
- Cloudinary account for media uploads.
- Stripe account for payment testing.
- PostgreSQL for production, if required.

### 1. Clone the Repository

Replace the placeholder with your actual GitHub repository URL.

```bash
git clone https://github.com/YOUR_USERNAME/ecommerce-store.git
cd ecommerce-store
```

### 2. Backend Setup

```bash
cd backend

python3 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

Create the environment file:

```bash
cp .env.example .env
```

Configure the environment variables before starting the server.

Run database checks and migrations:

```bash
python manage.py check
python manage.py makemigrations
python manage.py migrate
```

Create an administrator account:

```bash
python manage.py createsuperuser
```

Start the backend:

```bash
python manage.py runserver 127.0.0.1:8000
```

Backend URL:

`http://127.0.0.1:8000/`

### 3. Frontend Setup

Open a second terminal:

```bash
cd frontend

npm install
```

Create the frontend environment file:

```bash
cp .env.example .env
```

Start the development server:

```bash
npm run dev
```

Frontend URL:

`http://localhost:5173/`

### 4. Run Backend Tests

```bash
cd backend

python manage.py test catalog --verbosity 2
```

The project description reports 11 catalogue tests. Run the command above to verify the current repository state.

**Test coverage gap:** Product imports, dealer approval, reviews, and wishlist endpoints are currently untested. Additional automated test coverage for these areas is planned.

### 5. Build the Frontend

```bash
cd frontend

npm run build
```

The production build should be generated in the frontend build directory configured by Vite.

---

## 🔑 Environment Configuration

### Backend Environment

Create `backend/.env`:

```env
# Django
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# Database: SQLite development configuration
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

# PostgreSQL production configuration
# DB_ENGINE=django.db.backends.postgresql
# DB_NAME=luxmate_db
# DB_USER=postgres
# DB_PASSWORD=your-database-password
# DB_HOST=127.0.0.1
# DB_PORT=5432

# Cloudinary
CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret

# Stripe
STRIPE_SECRET_KEY=sk_test_your_key
STRIPE_WEBHOOK_SECRET=whsec_your_secret
STRIPE_PRICE_ID_BASIC=price_your_price_id
```

### Frontend Environment

Create `frontend/.env`:

```env
VITE_API_URL=http://127.0.0.1:8000/api
VITE_GOOGLE_CLIENT_ID=
```

The Google client ID is optional unless the corresponding authentication feature is enabled.

**Important:** Never commit real credentials, private API keys, database passwords, or webhook secrets.

---

## 🗃️ Database Setup

Luxmate uses SQLite for local development and supports a PostgreSQL configuration for production.

Run migrations:

```bash
cd backend

python manage.py makemigrations
python manage.py migrate
```

Check migration status:

```bash
python manage.py showmigrations
```

### Switching to PostgreSQL

1. Create a PostgreSQL database.
2. Configure the database environment variables.
3. Install the PostgreSQL driver.

```bash
pip install psycopg2-binary
```

4. Run migrations.

```bash
python manage.py migrate
```

For an existing SQLite database, use a proper database export/import or migration strategy rather than simply changing the database setting.

---

## 👤 User Roles and Permissions

| Role | Capabilities |
|---|---|
| `ADMIN` | Manage users, moderate products, approve dealer applications, import products |
| `DEALER` | Access dealer pricing and submit products |
| `DISTRIBUTOR` | Access eligible dealer pricing |
| `SALES_REP` | Access eligible dealer pricing |
| `SELLER` | Submit products and upload product media |
| `CUSTOMER` | Browse products, wishlist, reviews, and customer services |

### Registration Behaviour

The supplied implementation describes the following registration workflow:

- The first non-superuser account is bootstrapped as an administrator and receives an organization and owner membership.
- Later registrations receive the `CUSTOMER` role.
- Administrators can change user roles through the administrative API.

### Change a User Role Through Django Shell

```bash
cd backend

python manage.py shell
```

Then:

```python
from django.contrib.auth import get_user_model

User = get_user_model()

user = User.objects.get(username="someuser")
user.profile.role = "DEALER"
user.profile.save()

print(user.username, user.profile.role)
```

Only authorised administrators should be able to change user roles in production.

---

## 🔌 API Documentation

The API uses the `/api/` prefix.

Protected endpoints use JWT authentication:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

### Authentication API

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/register/` | Public | Register a user |
| POST | `/api/login/` | Public | Login and receive JWT tokens |
| GET | `/api/profile/` | Authenticated | Retrieve current profile |
| PATCH | `/api/admin/users/<int:pk>/role/` | Admin | Change a user's role |
| POST | `/api/logout/` | Planned | Server-side logout endpoint. Logout is currently handled client-side through `clearSession` in `auth.js`. |

### Catalogue API

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/api/catalog/categories/` | Public | Retrieve categories |
| GET | `/api/catalog/products/` | Public | Retrieve approved products |
| GET | `/api/catalog/products/<slug>/` | Public | Retrieve product details |
| POST | `/api/catalog/products/create/` | Authenticated | Submit a product |
| PATCH | `/api/catalog/products/<int:pk>/moderate/` | Admin | Moderate a product |
| GET | `/api/catalog/admin/products/pending/` | Admin | Retrieve pending products |
| POST | `/api/catalog/admin/products/import/` | Admin | Import products |
| POST | `/api/catalog/products/<int:pk>/upload-datasheet/` | Authenticated | Upload a PDF |
| GET/POST | `/api/catalog/wishlist/` | Authenticated | Retrieve or add wishlist items |
| DELETE | `/api/catalog/wishlist/<int:pk>/` | Authenticated | Remove wishlist item |
| GET/POST | `/api/catalog/products/<int:product_id>/reviews/` | Public read / Authenticated write | Product reviews |

### Dealer API

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/dealers/apply/` | Authenticated | Submit dealer application |
| GET | `/api/dealers/applications/` | Admin | List applications |
| PATCH | `/api/dealers/applications/<int:pk>/decision/` | Admin | Approve or reject application |

### Billing API

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/billing/checkout/` | Authenticated | Create Stripe Checkout session |
| POST | `/api/webhooks/stripe/` | Stripe signature | Process Stripe webhook |
| GET | `/api/billing/orders/` | Authenticated | Retrieve orders |
| GET | `/api/billing/quotes/` | Authenticated | Retrieve quotes |
| POST | `/api/billing/quotes/create/` | Authenticated | Create quote request |
| GET | `/api/billing/invoices/` | Authenticated | Retrieve invoices |

> Endpoint names and access permissions should be checked against the current Django URL configuration before treating this table as an exhaustive API contract.

---

## 🔎 Product Catalog API

The public product catalogue supports filtering and pagination.

### Query Parameters

| Parameter | Example | Description |
|---|---|---|
| `q` | `led bulb` | Search product information |
| `category` | `led-bulbs` | Filter by category |
| `brand` | `luxmate` | Filter by brand |
| `minPrice` | `100` | Minimum price |
| `maxPrice` | `5000` | Maximum price |
| `featured` | `true` | Featured products |
| `new` | `true` | New arrivals |
| `watt` | `12W` | Filter by `ProductVariant` wattage |
| `voltage` | `220V` | Filter by `ProductVariant` voltage |
| `pole` | `2` | Filter by `ProductVariant` pole |
| `color` | `White` | Filter by `ProductVariant` colour |
| `size` | `Medium` | Filter by `ProductVariant` size |
| `capacity` | `1000` | Filter by `ProductVariant` capacity |
| `sort` | `newest` | Sorting order |
| `page` | `1` | Page number |
| `limit` | `12` | Number of products per page |

**Variant attribute filtering:** The `watt`, `voltage`, `pole`, `color`, `size`, and `capacity` parameters filter attributes on `ProductVariant`. They do not filter values stored in `ProductSpecification`.

### Sorting Options

- `newest`
- `oldest`
- `price_asc`
- `price_desc`

### Known Query Limitation

> **Known limitation:** The `?minPrice=`, `?maxPrice=`, `?sort=price_asc`, and `?sort=price_desc` parameters join the `variants` relationship. Currently, `distinct()` is applied only when a variant-attribute filter is present. Consequently, a product with multiple variants may appear more than once in the results. A query fix is planned.

### Example Requests

```bash
# Retrieve products
curl "http://127.0.0.1:8000/api/catalog/products/"

# Search products
curl "http://127.0.0.1:8000/api/catalog/products/?q=led"

# Filter by category
curl "http://127.0.0.1:8000/api/catalog/products/?category=lighting"

# Filter by brand
curl "http://127.0.0.1:8000/api/catalog/products/?brand=luxmate"

# Filter by price
curl "http://127.0.0.1:8000/api/catalog/products/?minPrice=100&maxPrice=5000"

# Filter by variant wattage and sort
curl "http://127.0.0.1:8000/api/catalog/products/?watt=12W&sort=price_asc"

# Featured products
curl "http://127.0.0.1:8000/api/catalog/products/?featured=true"

# Pagination
curl "http://127.0.0.1:8000/api/catalog/products/?page=2&limit=12"
```

### Example Pagination Response

```json
{
  "results": [],
  "page": 1,
  "limit": 12,
  "total": 0,
  "pages": 0
}
```

---

## 🧾 Bulk Import

Administrators can import multiple products using a CSV or XLSX file.

**Endpoint:**

```http
POST /api/catalog/admin/products/import/
```

**Authentication:** Administrator JWT required.

**Content type:** `multipart/form-data`

**File field:** `file`

### Example CSV Format

```csv
category,subcategory,brand,sku,name,description,watt,voltage,color,pole,size,capacity,price,dealer_price,stock,features
Lighting,LED Bulbs,Luxmate,LM-001,LED Bulb 12W,Energy efficient LED bulb,12W,220V,White,1,Standard,NA,250,220,100,Energy Saving|Long Life
Lighting,LED Tubes,Luxmate,LM-002,LED Tube 20W,LED tube light,20W,220V,White,1,Standard,NA,450,400,50,Low Power|Bright Light
```

The exact accepted column names should match the importer implementation in `catalog/import_views.py`.

### Import Workflow

1. Administrator uploads the file.
2. Backend validates the uploaded file.
3. The importer reads CSV or XLSX data.
4. Category, subcategory, and brand records are resolved.
5. Product records are created or updated using SKU.
6. Product variants are created.
7. Validation errors are returned to the administrator.

### Example Upload Request

```bash
curl -X POST \
  http://127.0.0.1:8000/api/catalog/admin/products/import/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@products.csv"
```

### Example Response

```json
{
  "created": 2,
  "errors": []
}
```

The response above is illustrative. The actual response depends on the importer implementation and uploaded data.

---

## 💳 Stripe Webhook Testing

Luxmate uses Stripe Checkout and webhook integration.

### 1. Install Stripe CLI

Follow the official installation instructions:

[https://docs.stripe.com/stripe-cli](https://docs.stripe.com/stripe-cli)

### 2. Authenticate

```bash
stripe login
```

### 3. Forward Webhook Events

```bash
stripe listen --forward-to localhost:8000/api/webhooks/stripe/
```

The CLI displays a webhook signing secret. Add that value to `backend/.env`:

```env
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret
```

### 4. Trigger a Test Event

```bash
stripe trigger checkout.session.completed
```

### Important

- Use Stripe test keys during development.
- Never expose secret keys in frontend code.
- Verify webhook signatures.
- Do not trust payment success based only on frontend redirects.
- Confirm the backend updates the relevant subscription or order state.

**Current implementation status:** Stripe webhook signature verification is implemented. Subscription-state synchronisation for `checkout.session.completed`, `customer.subscription.updated`, and `customer.subscription.deleted` is planned.

---

## 🖥️ Application Pages

The frontend project structure describes the following pages and components.

| Page / Component | Purpose |
|---|---|
| Home | Landing page and featured products |
| Catalog | Product browsing and filtering |
| Product Detail | Product information and variants |
| Login | User authentication |
| Register | New user registration |
| Profile | User profile |
| Admin Dashboard | Product and user administration |
| Dealer Dashboard | Dealer-related functionality |
| Upload | Product submission |
| Wishlist | Saved products |
| Billing | Billing-related interface |
| Navbar | Navigation and search |
| MobileNav | Mobile navigation |
| SearchBar | Product search |
| MegaMenu | Category navigation |
| CompareDrawer | Product comparison interface |
| QuickView | Product quick preview |
| DatasheetUpload | PDF upload interface |

The availability of individual page actions depends on the corresponding backend endpoints and frontend implementation.

---

## ✅ Verification Checklist

Use this checklist when testing a local development setup.

### Backend

- [ ] Django starts without errors.
- [ ] `python manage.py check` succeeds.
- [ ] Database migrations complete.
- [ ] Administrator account can be created.
- [ ] Registration works.
- [ ] Login returns valid tokens.
- [ ] Profile endpoint returns the current user.
- [ ] Product categories load.
- [ ] Approved products appear in the catalogue.
- [ ] Product submission requires authentication.
- [ ] Product moderation is restricted to administrators.
- [ ] Dealer applications can be submitted.
- [ ] Bulk import validates uploaded files.
- [ ] Stripe webhook signatures are checked.

### Frontend

- [ ] Vite starts successfully.
- [ ] React application loads.
- [ ] Navigation works.
- [ ] Product catalogue displays products.
- [ ] Search and filters work.
- [ ] Product details load.
- [ ] Login and registration work.
- [ ] Role-based interfaces behave correctly.
- [ ] Upload forms validate inputs.
- [ ] Responsive layouts work on mobile and desktop.

### Security

- [ ] Environment files are excluded from Git.
- [ ] JWT-protected endpoints reject unauthenticated requests.
- [ ] Admin-only endpoints reject non-admin users.
- [ ] Upload validation is enabled.
- [ ] Stripe webhook signatures are verified.
- [ ] Production uses HTTPS.
- [ ] Debug mode is disabled in production.

### Test Coverage Gap

The following areas are currently untested and require additional automated tests:

- Product imports.
- Dealer approval.
- Review endpoints.
- Wishlist endpoints.

Additional automated test coverage for these areas is planned.

---

## 🔐 Security Considerations

Security is important because Luxmate handles user accounts, product submissions, media uploads, and payment-related workflows.

### 1. Protect API Keys

Never commit the following:

```text
.env
.env.*
```

Use environment variables for:

- Django secret key.
- Database credentials.
- Cloudinary credentials.
- Stripe secret key.
- Stripe webhook signing secret.

### 2. Authentication and Permissions

- Use JWT authentication for protected endpoints.
- Restrict administrative operations.
- Validate role changes on the backend.
- Do not rely only on frontend role checks.
- Apply object-level ownership checks where necessary.

### 3. Upload Validation

For image, PDF, CSV, and XLSX uploads:

- Validate file extensions.
- Validate actual file content and MIME type.
- Apply file-size limits.
- Generate safe filenames.
- Reject unexpected file types.
- Avoid trusting client-provided filenames.
- Store uploaded media using the configured storage provider.

**Current product image upload limitation:** Image validation currently relies on the client-provided `content_type`. Invalid files may raise an unhandled exception and return HTTP 500. There is currently no enforced 1–5 image limit. Stronger server-side validation and image-count restrictions are required.

### 4. Database Security

- Use parameterised ORM queries.
- Keep database credentials outside source code.
- Restrict production database access.
- Back up important data.
- Use HTTPS connections where supported.

### 5. Payment Security

- Keep Stripe secret keys on the backend.
- Verify webhook signatures.
- Validate payment status server-side.
- Avoid trusting client-submitted prices.
- Use Stripe test mode during development.

### 6. Production Configuration

Before production deployment:

```env
DEBUG=False
SECRET_KEY=your-production-secret
ALLOWED_HOSTS=your-domain.com
```

Configure CORS, CSRF trusted origins, secure cookies, HTTPS, and trusted proxy settings according to the deployment environment.

---

## 📦 Implemented vs. Planned

The following table separates the documented project functionality from features that should be verified or completed before being advertised as production-ready.

| Feature | Status |
|---|---|
| Django REST API | Implemented |
| React + Vite frontend | Implemented |
| JWT authentication | Implemented |
| Six user roles | Implemented |
| Product catalogue models | Implemented |
| Product categories and brands | Implemented |
| Product variants | Implemented |
| Dealer pricing fields | Implemented |
| Product moderation workflow | Implemented |
| Product image upload integration | Implemented (partial) |
| PDF datasheet upload integration | Implemented |
| CSV/XLSX import endpoint | Implemented |
| Dealer application workflow | Implemented |
| Wishlist models and endpoints | Implemented (partial) |
| Review models and endpoints | Implemented (partial) |
| Stripe Checkout integration | Implemented |
| Stripe webhook signature verification | Implemented |
| Stripe subscription-state synchronisation for `checkout.session.completed`, `customer.subscription.updated`, and `customer.subscription.deleted` | Planned |
| PostgreSQL production configuration | Configuration-ready |
| Tenant-aware moderation | Planned — `ModerateProductView` currently checks the user's role but does not verify organization ownership or tenant boundaries. |
| Server-side logout endpoint (`POST /api/logout/`) | Planned — logout is currently client-side through `clearSession` in `auth.js`. |
| Duplicate review error handling | Planned — duplicate reviews can currently trigger a database integrity error and return HTTP 500 instead of HTTP 400. |
| Duplicate wishlist error handling | Planned — duplicate wishlist additions can currently trigger a database integrity error and return HTTP 500. |
| Product image validation and image-count limits | Planned — current validation relies on client-provided `content_type`, invalid files can cause HTTP 500, and no 1–5 image cap is enforced. |
| Product catalogue duplicate-result query fix | Planned — price filtering and sorting can return duplicate products when products have multiple variants. |
| Automated tests for imports, dealer approval, reviews, and wishlist endpoints | Planned — these areas are currently untested. |
| Production deployment hardening | Requires verification |
| Automated frontend testing | Planned |
| Advanced audit logging | Planned |
| Advanced analytics dashboard | Planned |
| Persistent product import history | Planned |
| Comprehensive role/tenant isolation testing | Planned |

> "Implemented" indicates functionality described in the project specification. Verify the current code and test results before making production-readiness claims.

---

## 🚀 Deployment

Luxmate has two independently deployable applications:

- Django REST API backend.
- React + Vite frontend.

### Backend Deployment

A Python-compatible hosting provider can run the Django application.

Typical production steps:

1. Connect the backend repository.
2. Configure the Python runtime.
3. Install `backend/requirements.txt`.
4. Configure production environment variables.
5. Configure PostgreSQL.
6. Run migrations.
7. Configure static and media storage.
8. Start the application using Gunicorn.

Example start command:

```bash
gunicorn backend.wsgi:application --bind 0.0.0.0:$PORT
```

The exact import path and working directory must match the deployed repository structure.

### Frontend Deployment

The React application can be deployed using Vercel or another static frontend hosting provider.

Build configuration:

| Setting | Value |
|---|---|
| Root Directory | `frontend` |
| Build Command | `npm run build` |
| Output Directory | `dist` |
| Install Command | `npm install` |

Set the production API URL:

```env
VITE_API_URL=https://your-backend-domain.com/api
```

### Deployment Environment Variables

Backend:

```env
SECRET_KEY=your-production-secret
DEBUG=False
ALLOWED_HOSTS=your-backend-domain.com
DB_ENGINE=django.db.backends.postgresql
DB_NAME=your_database
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=your_database_host
DB_PORT=5432
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
STRIPE_SECRET_KEY=sk_live_your_key
STRIPE_WEBHOOK_SECRET=whsec_your_secret
```

Frontend:

```env
VITE_API_URL=https://your-backend-domain.com/api
```

### Production Deployment Checklist

- [ ] `DEBUG=False`
- [ ] Strong Django `SECRET_KEY`
- [ ] Correct `ALLOWED_HOSTS`
- [ ] Production database configured
- [ ] Database migrations applied
- [ ] CORS configured for the frontend domain
- [ ] CSRF trusted origins configured
- [ ] Cloudinary credentials configured
- [ ] Stripe production credentials configured
- [ ] Stripe webhook URL configured
- [ ] HTTPS enabled
- [ ] Static files configured
- [ ] Database backups configured
- [ ] Error logging enabled
- [ ] Production API tested
- [ ] Frontend API URL updated

---

## 🔮 Future Improvements

Potential improvements for future development:

### Platform Improvements

- Advanced multi-tenant organisation isolation.
- Product inventory management.
- Order fulfilment and delivery tracking.
- Advanced dealer and distributor dashboards.
- Product comparison improvements.
- Product recommendations.
- Advanced reporting and analytics.

### Security Improvements

- Comprehensive audit logging.
- Login rate limiting.
- Stronger session and token management.
- Automated dependency vulnerability checks.
- More extensive permission tests.
- File scanning and upload security improvements.

### Technical Improvements

- Redis caching.
- Background processing with Celery.
- Automated frontend tests.
- CI/CD workflows with GitHub Actions.
- Structured application logging.
- Monitoring and error reporting.
- Database backup automation.

---


---

## AI Layer Implementation Status

The AI layer has been implemented on top of Luxmate using **Gemini API**, **Django REST Framework**, **pgvector**, and **Celery + Redis**. The core backend is complete and tested. Some optional admin UI and low-priority endpoints remain for future work.

### Implemented & Verified

| Feature | Endpoint | Status |
|---|---|---|
| AI Customer Chat (RAG) | `POST /api/ai/chat/` | Implemented (tested) |
| Semantic / Smart Search | `GET /api/ai/search/` | Implemented (tested) |
| Company Knowledge RAG | `AIKnowledge`, `Document`, `DocumentChunk` + `rag.py` | Implemented (tested) |
| AI Product Comparison | `POST /api/ai/compare/` | Implemented (tested) |
| AI Recommendations | `GET /api/ai/recommend/<product_id>/` | Implemented (tested) |
| AI Product Description Generator | `POST /api/ai/describe/` | Implemented (tested) |
| PDF Catalogue Import (preview workflow) | `POST /api/ai/import/upload/`, `GET /api/ai/import/<job_id>/`, `POST /api/ai/import/<job_id>/approve/` | Implemented (tested) |
| Editable Import Preview | `PATCH /api/ai/import/<pk>/edit/` | Implemented (tested) |
| AI Image OCR | `POST /api/ai/ocr/` | Implemented (tested) |
| AI Quote Generator | `POST /api/ai/quote/` | Implemented (tested) |
| AI Translation | `POST /api/ai/translate/` | Implemented (tested) |
| AI Admin Analytics | `POST /api/ai/insights/` | Implemented (tested) |
| Auto Category Detection | `POST /api/ai/categorize/` | Implemented (tested) |
| Auto Specification Extraction | `POST /api/ai/extract-specs/` | Implemented (tested) |
| AI Warranty Assistant | `POST /api/ai/warranty/` | Implemented (tested) |

### Additional AI Endpoints

- `POST /api/ai/chat/` — RAG-powered customer support
- `GET /api/ai/search/?q=&limit=` — semantic + keyword hybrid search
- `POST /api/ai/describe/` — admin-only description generator
- `POST /api/ai/compare/` — product comparison table
- `GET /api/ai/recommend/<product_id>/` — related product recommendations
- `POST /api/ai/import/upload/` — upload PDF catalogue (admin)
- `GET /api/ai/import/<job_id>/` — import job status + preview rows (admin)
- `PATCH /api/ai/import/<pk>/edit/` — edit preview row (admin)
- `POST /api/ai/import/<job_id>/approve/` — approve + create products (admin)
- `DELETE /api/ai/import/<job_id>/` — delete import job (admin)
- `POST /api/ai/ocr/` — image OCR via Gemini Vision (admin)
- `POST /api/ai/quote/` — quotation text generation
- `POST /api/ai/translate/` — translation via Gemini
- `POST /api/ai/insights/` — admin analytics via Gemini
- `POST /api/ai/categorize/` — auto category/subcategory detection (admin)
- `POST /api/ai/extract-specs/` — auto technical specification extraction (admin)
- `POST /api/ai/warranty/` — warranty eligibility assistant

### Backend Services

All logic is modular under `backend/ai/services/`:

| File | Purpose |
|---|---|
| `gemini_client.py` | Gemini chat / vision / embed wrapper with retries and `GeminiError` |
| `rag.py` | Chunking, embedding, retrieval, answer + citation support (pgvector + JSON fallback) |
| `semantic_search.py` | Hybrid search over approved catalogue products |
| `pdf_importer.py` | PDF → structured preview data via Gemini Vision |
| `comparator.py` | Product comparison table builder |
| `recommender.py` | Product recommendation logic |

### AI Models

- `AIKnowledge`
- `Document`
- `DocumentChunk`
- `ChatHistory`
- `ImportJob`
- `ImportProduct`
- `AIRecommendation`

### Background Processing

- Celery + Redis wired
- Tasks in `backend/ai/tasks.py`
  - `task_run_import_job`
  - `task_embed_document`
  - `task_embed_knowledge`

### Frontend

| Component | File | Status |
|---|---|---|
| AI Chat Widget | `frontend/src/components/ai/AIChatWidget.jsx` | Implemented |
| Semantic Search Bar | `frontend/src/components/ai/SemanticSearchBar.jsx` | Implemented |
| API Client | `frontend/src/api/ai.js` | Implemented |
| App Mount | `frontend/src/App.jsx` | Implemented |
| Navbar Mount | `frontend/src/components/Navbar.jsx` | Implemented |

### Tests

- `python manage.py test ai` → **15 tests passing**
- `python manage.py test catalog` → **11 tests passing**
- Frontend build: `npm run build` → **passes**

### Remaining / Optional Work

The following features from the original AI roadmap are **not yet implemented** or are **UI-only gaps**:

| Feature | Status |
|---|---|
| Admin React UI for PDF catalogue import & preview editing | Optional — backend endpoints are live and tested |
| Admin React form for product description generation | Optional — `/api/ai/describe/` works via API |
| Admin React comparison table UI | Optional — `/api/ai/compare/` works via API |
| Admin React recommendation rail | Optional — `/api/ai/recommend/<id>/` works via API |
| Automatic product image extraction from PDF pages | Planned — `pdf_importer.py` returns text/JSON; image attachment is a future enhancement |
| Dealer-specific AI assistant prompt | Planned — can reuse `/api/ai/chat/` with a dealer-specific system prompt |
| Production deployment hardening | Requires verification |

### AI Layer Verification Summary

- Django check: no issues
- AI tests: 15/15 pass
- Catalog tests: 11/11 pass
- Redis: PONG
- Gemini model: `gemini-3.5-flash-lite`
- Live smoke test:
  - `/api/ai/chat/` returned a real Gemini answer
  - `/api/ai/translate/` returned Bangla translation
  - `/api/ai/warranty/` returned a Gemini eligibility explanation


## 📄 License

This project is currently maintained as a development project.

A formal open-source license should be added to the repository before redistribution. Until then, no additional reuse permissions should be assumed.

---

## 👨‍💻 Development

Contributions and improvements can be organised around:

- Backend API development.
- Frontend UI development.
- Database optimisation.
- Product catalogue enhancements.
- Authentication and security.
- Testing and deployment.

For development, create a feature branch:

```bash
git checkout -b feature/your-feature-name
```

After making changes:

```bash
git add .
git commit -m "Add: describe your changes"
git push origin feature/your-feature-name
```

---

<p align="center">
  <strong>Luxmate — Powering Smarter Electrical Commerce.</strong>
</p>

<p align="center">
  Built with Django, Django REST Framework, React, Vite, and Material UI.
</p>