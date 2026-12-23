# Screenshots for the user guides

The images in `docs/guides/img/` come from the real app, running locally with made-up people and records. Take them again
when a screen changes. Never take them from a real lab: this repository is public.

| File | What it does |
|---|---|
| `rename_stubs.py` | Gives the backend's stub people and benches plain names |
| `seed_catalog.py` | Adds rooms, licenses, projects and eight weeks of usage |
| `seed_records.py` | Adds bookings, keys, tickets, requisitions, audits and more, through the API as each stub person |
| `seed_live.py` | Adds what must be recent: agent status, sensor readings and connected devices |
| `capture.mjs` | Opens each page as the right person and saves a PNG |

**Use a throwaway database.** The scripts change and delete records.

## 1. Start the app

You need PostgreSQL (a UTF-8 database), Redis, and a separate checkout of the frontend and the backend. `tools/stubs` in the
backend has its own documentation.

In the frontend's `.env.local`:

```ini
VITE_COMPANY_NAME=Example Labs
VITE_COMPANY_EMAIL_DOMAIN=example.com
```

In the backend's `.env`, set the database and Redis, and raise the limits, because the scripts sign in and write a lot:

```ini
THROTTLE_AUTH_REFRESH=3000/min
THROTTLE_AUTH_IP=3000/min
THROTTLE_USER=6000/min
THROTTLE_ANON=3000/min
```

Then, in the backend checkout, with `DOCS` as the path of this folder:

```bash
python $DOCS/rename_stubs.py .
python -m tools.stubs dev init
python -m tools.stubs dev up --frontend <frontend checkout>   # keep it running; use a second terminal
```

The sign-in page is taken from a build without the stub sign-in buttons. In the frontend checkout, build without
`VITE_STUB_ENTRA_URL` into another folder and serve it on port 4174 with `vite preview`.

## 2. Add the sample data

In the backend checkout, once and in this order:

```bash
python manage.py seed_reference_models
python -m tools.stubs room seed
python manage.py shell < $DOCS/seed_catalog.py
PYTHONPATH=. python $DOCS/seed_records.py
python manage.py backfill_analytics_daily_snapshots --since <date 56 days ago>
python manage.py shell < $DOCS/seed_live.py
```

Then empty the Redis cache of this local app, so that pages do not show old figures.

## 3. Take the screenshots

Run `seed_live.py` again first. **Monitoring** and **Telemetry** show devices as offline when their data is older than
two minutes, so take those two straight after it. In the root of this repository:

```bash
node scripts/screenshots/capture.mjs --out shots monitoring telemetry   # only these
node scripts/screenshots/capture.mjs --out shots                        # all, about 2 minutes
```

`capture.mjs` needs [Playwright](https://playwright.dev) with Chromium. It prints the ones that failed. Look at every image
before you use it.

## 4. Put them in the guides

Convert the images to WebP (needs Pillow):

```bash
python - <<'EOF'
from pathlib import Path
from PIL import Image
for png in Path("shots").glob("*.png"):
    Image.open(png).convert("RGB").save(f"docs/guides/img/{png.stem}.webp", quality=82, method=6)
EOF
```

In a guide, describe what the image shows in the alt text. Readers can select it to open it at full size:

```md
![The Create Booking form](../img/booking-form.webp)
```

Add `#small` to the path for a small window, or `#menu` for the left menu. A missing image fails the build.
