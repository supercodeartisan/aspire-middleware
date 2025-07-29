# Vega tasks and credentials

## 1. Where `vega_settings` (credentials) come from

`vega_settings` is built from **environment variables** with the prefix `VEGA_`, loaded when Django starts (and from `.env` via `python-dotenv` in settings).

| Env variable           | Used for |
|------------------------|----------|
| `VEGA_CLIENT_ID`       | Vega API auth (used by `VegaCollectorService` and the Celery task) |
| `VEGA_CLIENT_PASSWORD` | Vega API auth |
| `VEGA_DONATIONS_URL`   | Donations integration (used elsewhere; not in the collector task) |
| `VEGA_SECRET_TOKEN`    | Webhook auth (`X-Vega-Auth` header validation in transactions API) |

**How to set them**

1. **Edit your `.env`** in the project root (`aspire-middleware/.env`):

   ```env
   VEGA_CLIENT_ID=your_vega_client_id
   VEGA_CLIENT_PASSWORD=your_vega_client_password
   VEGA_DONATIONS_URL=https://...
   VEGA_SECRET_TOKEN=your_webhook_secret
   ```

2. **Where to get the values**
   - These are **Vega (api-aspire.vega.works) credentials**, not stored in the repo.
   - You get them from:
     - Your Vega/Aspire account or admin, or
     - Infisical (if your team stores them there; the Docker entrypoint exports from Infisical to `.env`).
   - For local dev without real Vega access, you can leave them empty; the Celery task and collector will then fail when they try to call the Vega API (expected).

**Reference:** `website/settings/third_party/vega.py` defines `VegaSettings` (pydantic-settings) with `env_prefix = "VEGA_"` and `env_file = ".env"`. Defaults are empty strings so the app starts without them.

---

## 2. Development / testing status of the Vega tasks

### `import_monthly_sales_report` (Celery task in `vega/tasks/tasks.py`)

- **What it does**
  1. Calls `VegaCollectorService(client_id=vega_settings.client_id, client_password=vega_settings.client_password)`.
  2. `initialize_dependencies()` then `run_vip_query_collector()` → fetches “VIP Monthly Sales Query Counts” from Vega API and inserts into `VIPMonthlySales`.
  3. Aggregates from `VIPMonthlySales` (by month, `attribute_1`, sum of `pay_amount_any`) and writes to `VIPRetentionByDonor` via `update_or_create(index=..., report_date=..., defaults={"amount": ...})`.

- **Indicators of “how far it got”**
  - **Scheduling:** The task is **not** in the Celery beat schedule. In `website/celery.py` the entry for `import_monthly_sales_report` is **commented out** (lines 23–28). So it is **never run automatically**; it only runs if triggered manually (e.g. `task.apply_async()` or from shell).
  - **Tests:** There are **no** tests in the repo that run or mock `import_monthly_sales_report`, `VegaCollectorService`, or the VIP report aggregation (e.g. `vega/tests/` has no such tests). Other tests use `vega_settings.secret_token` for webhook auth only.
  - **Data flow:** The code path is implemented end-to-end (Vega API → `VegaCollector` → `VIPMonthlySales` → aggregation → `VIPRetentionByDonor`), but without the beat schedule or tests there is no built-in indication that it has been run or validated in an environment.

**Conclusion:** Implementation is in place; **scheduling and automated/testing usage are not**. To “see it work” you need valid Vega credentials and to run the task (or the equivalent logic) manually.

### Management command `import` (`imports/management/commands/import.py`)

- The command is for the **payment-details** collector (campaign, from_date, to_date), not for the VIP monthly sales report.
- It currently calls `service.run_collector(...)`, but `VegaCollectorService` has no method `run_collector`; it has `run_payment_details_collector` and `run_vip_query_collector`. So **the management command will raise an error** if run as-is. It should be updated to call `run_payment_details_collector` with the resolved campaign/date parameters.

---

## 3. How to run and test the VIP monthly sales flow

### Option A: Run the Celery task manually (with Celery worker + broker)

1. Set Vega credentials in `.env`:
   ```env
   VEGA_CLIENT_ID=...
   VEGA_CLIENT_PASSWORD=...
   ```
2. Start Redis (or Memurai) and Celery worker + beat if you use beat.
3. In a Django shell or script:
   ```python
   from vega.tasks.tasks import import_monthly_sales_report
   import_monthly_sales_report.delay()
   ```
   Or call the function directly (synchronous):
   ```python
   import_monthly_sales_report()
   ```

### Option B: Call the collector logic from Django shell (no Celery)

```python
from website.settings import vega_settings
from imports.vega.services.collector_service import VegaCollectorService
from vega import models as vega_models
import datetime
from django.db import models as django_models
from dateutil.relativedelta import relativedelta

# 1) Pull from Vega into VIPMonthlySales
service = VegaCollectorService(
    client_id=vega_settings.client_id,
    client_password=vega_settings.client_password,
)
service.initialize_dependencies()
service.run_vip_query_collector()

# 2) Inspect raw data
print(vega_models.VIPMonthlySales.objects.count())
print(vega_models.VIPMonthlySales.objects.values("report_date", "attribute_1").distinct()[:5])

# 3) Aggregation into VIPRetentionByDonor is in the task; you can run the task
# or re-run the aggregation logic from vega/tasks/tasks.py (lines 31–62) in the shell.
```

### Option C: Re-enable the Celery beat schedule

In `website/celery.py`, uncomment the `import_monthly_sales_report` entry in `app.conf.beat_schedule` so it runs on a schedule (e.g. hourly). Ensure a Celery beat process is running and workers are connected to the same broker.

---

## 4. Quick checklist

| Item | Status |
|------|--------|
| Credentials source | `.env` → `VEGA_CLIENT_ID`, `VEGA_CLIENT_PASSWORD`, etc.; populated by you or Infisical |
| Task implemented | Yes (`vega/tasks/tasks.py`) |
| Task scheduled (Celery beat) | No (commented out) |
| Unit/integration tests for this task | None found |
| Management command for payment details | Broken: calls `run_collector` (should call `run_payment_details_collector`) |
| How to “see it work” | Set Vega credentials, then run task or collector + aggregation manually (see above) |
