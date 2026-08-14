# Dream Tee — Django

A t-shirt shop with a browser-based design studio: browse ready-made tees, design
your own on a canvas, and check out with live pricing.

This is a full port of the original **Next.js 14 + TypeScript + Prisma** app to
**Django 6.1**. Every page, model and API route from the original is here — see
[Port notes](#port-notes) for the handful of places where behaviour deliberately
differs.

## Requirements

- Python 3.12+ (developed on 3.14)
- PostgreSQL (optional — SQLite is used automatically if `DATABASE_URL` is unset)

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # then edit it, see below
python manage.py migrate
python manage.py seed_products   # load the 7 catalog tees
python manage.py runserver
```

The site is then at http://127.0.0.1:8000/.

To get into the store admin panel at `/admin/`:

```bash
python manage.py createadmin --email you@example.com --password yourpassword --name "Your Name"
```

### Environment

`.env` is read at startup; anything already in the environment wins.

| Variable | Default | Notes |
| --- | --- | --- |
| `SECRET_KEY` | insecure dev value | **Set this in production.** |
| `DEBUG` | `False` | `True` for local development. |
| `DATABASE_URL` | `sqlite:///db.sqlite3` | e.g. `postgresql://user:pass@localhost:5432/dreamtee`. |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated. |
| `CSRF_TRUSTED_ORIGINS` | empty | Comma-separated, needed behind HTTPS proxies. |
| `SECURE_SSL_REDIRECT` | `True` | Production only. Set `False` if a proxy already redirects. |
| `SECURE_HSTS_SECONDS` | `0` | Production only. `31536000` for a year. |
| `SECURE_HSTS_INCLUDE_SUBDOMAINS` | `False` | Only once every subdomain is HTTPS-only. |
| `SECURE_HSTS_PRELOAD` | `False` | Needed to submit to the browser preload list. |

With `DEBUG=False` the app switches on secure cookies, HSTS, content-type
nosniff, `SECURE_PROXY_SSL_HEADER`, and WhiteNoise's compressed manifest static
storage — so run `collectstatic` before serving.

## Apps

| App | What lives there |
| --- | --- |
| `accounts` | Custom `User` (email login, USER/ADMIN roles), signup/login/profile |
| `core` | Home page, staff admin panel (`/admin/`), JSON API (`/api/`) |
| `shop` | `Product`, `CustomDesign`, `CartItem`, the catalog data, cart logic |
| `builder` | The design studio: config payload, live pricing, save-to-cart |
| `orders` | Checkout, order dashboard, detail view with tracking timeline |

`shop/catalog.py` is a direct port of the old `data/catalog.ts`: materials,
fits, colours, sizes, the seven ready-made products, and `calculate_custom_price`
(base $18, material and fit uplifts, a design-complexity multiplier, then a 5%
discount at 5 units and 10% at 10).

## Routes

| URL | Page |
| --- | --- |
| `/` | Home |
| `/shop/`, `/shop/<slug>/` | Listing and product detail |
| `/shop/cart/` | Cart |
| `/builder/` | Design studio |
| `/orders/checkout/` | Checkout |
| `/orders/`, `/orders/<reference>/` | Order dashboard and tracking |
| `/signup/`, `/login/`, `/logout/`, `/profile/` | Accounts |
| `/admin/` | Store admin panel (products, catalog sync, order management) |
| `/django-admin/` | Django's own admin |
| `/api/…` | JSON API mirroring the old Next.js routes |

## Management commands

```bash
python manage.py seed_products            # create missing catalog products
python manage.py seed_products --update   # also refresh existing rows
python manage.py createadmin --email … --password … --name …
```

## Tests

```bash
python manage.py test
```

Covers catalog pricing, cart merging across login, checkout, order tracking,
builder save/price, the admin panel guards and every API endpoint.

## Port notes

Where this differs from the original, and why:

- **Cart is in the database.** The old cart lived in a zustand store, so it was
  lost on refresh and never reached the server. Here it's `CartItem` rows keyed
  by user, or by session key for anonymous visitors — and the anonymous cart is
  merged onto the account on login or signup.
- **Prices are calculated server-side.** The old `/api/cart` and `/api/orders`
  routes stored whatever `unitPrice` the browser sent. Custom tees are repriced
  from their stored options, and order totals come from the cart rows.
- **Sessions replace the hand-rolled token.** Django's signed session cookie
  replaces the old `Session` table and `session-token` cookie, so that table is
  gone. Cookie lifetime is still 30 days.
- **Admin access is checked before the view runs.** The old `/admin` pages
  fetched their data and then redirected client-side if you weren't an admin.
- **Money is `Decimal` throughout**, not JavaScript floats.
- **The design studio is server-rendered** with Konva (vendored in
  `static/vendor/`) driving the canvas from `static/js/builder.js`. Saving falls
  back to a normal form POST when JavaScript is unavailable.
- **Anonymous visitors get a session cart** from the API instead of a `401`.

## Deployment

`Procfile` runs gunicorn. Before serving:

```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

Set `DEBUG=False`, a real `SECRET_KEY`, `ALLOWED_HOSTS`, and `DATABASE_URL`.
