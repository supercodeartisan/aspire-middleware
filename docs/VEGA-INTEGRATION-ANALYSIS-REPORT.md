# Vega Integration Analysis Report

**Project:** aspire-middleware  
**Date:** February 2025  
**Purpose:** Analysis of Vega integration features, development status, and operational evidence

---

## Executive Summary

This report analyzes the Vega integration within aspire-middleware across eight areas: Subscription, Recharging, Vega integration, Order updates, Adhoc reports, RecurringPayment table, VIP report flow, and credentials management. The codebase shows complete implementation for most features, but there is **no evidence** that several high-priority flows (subscription, recharging, VIP reports) have been exercised in production or validated by automated tests.

---

## 1. Subscription

### 1.1 Implementation Status

Subscription handling is implemented in the webhook pipeline and Spreedly→Vega flow.

**Model definition** (`transactions/models.py`):

```python
class RecurringPayment(TimeStampedModel):
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=True
    )
```

**Webhook processing** (`transactions/tasks/save_vega_event.py`):

```python
if event_scheme.transaction.recurring_payment:
    recurring_payment, _ = transaction_models.RecurringPayment.objects.update_or_create(
        **event_scheme.transaction.recurring_payment.model_dump()
    )
    transaction.recurring_payment = recurring_payment
```

**Schema** (`transactions/api/backend/restful/schemas/schemas.py`):

```python
class RecurringPaymentScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="RecurringPaymentID")
```

### 1.2 Finding

The `transactions_recurringpayment` table is empty. RecurringPayment records are only created when Vega sends webhook events with `RecurringPaymentID != -1`. Test fixtures and typical one-off donation events use `-1`, which is treated as "no recurring payment."

---

## 2. Recharging

### 2.1 Implementation Status

Recharging is modeled as part of recurring/subscription flows.

**Spreedly→Vega mapping** (`spreedly_integration/tasks/services/send_transaction_to_vega_service.py`):

```python
spreedly_frequency_type = (
    spreedly_transaction.transaction_metadata.get("order_type")
)

vega_transaction_type = (
    "Monthly" if spreedly_frequency_type in ["subscription", "renewal"] else "OneOff"
)

vega_transaction = vega_schemas.CreateDonationSchema(
    ...
    FrequencyType=vega_transaction_type,
    ...
    RecurringPaymentToken="",
    ...
)
```

### 2.2 Finding

Subscription and renewal types are correctly mapped to Vega's "Monthly" donation type. There is no separate "recharge" concept; recharging is treated as renewal. No evidence of live recharging flows in production.

---

## 3. Vega Integration

### 3.1 Inbound (Vega → Middleware)

**Webhook endpoint** (`transactions/api/backend/restful/views/views.py`):

```python
router = fastapi.APIRouter(
    prefix="/vega",
    tags=["vega"],
    dependencies=[fastapi.Depends(service.verify_vega_token)]
)

@router.post(path="/webhook", status_code=fastapi.status.HTTP_204_NO_CONTENT)
async def vega_webhook(self, request: fastapi.Request) -> None:
    await self.webhook_service.process_webhook(request=request)
```

**Flow:** `RawVegaWebhook` → `parse_vega_webhook` (Celery) → `save_vega_event_to_database`

### 3.2 Outbound (Middleware → Vega)

**VegaAPIRequester** (`imports/vega/requester/requester.py`):

```python
def send_transaction(self, transaction_data: dict) -> dict:
    postfix = "/api/Donations"
    return self.make_request(..., method="POST", ...)

def fetch_report_loader(self, name, from_date, to_date, **additional_parameters) -> dict:
    postfix = "/api/ReportLoader"
    # GET with ReportName, FromDate, ToDate, etc.

def fetch_query_loader(self, name: str) -> dict:
    postfix = "/api/QueryLoader"
    # GET with QueryName
```

**Authentication:**

```python
def get_session(self, client_id: str, client_password: str) -> requests.Session:
    self.session = requests.Session()
    self.session.auth = (client_id, client_password)
    return self.session
```

---

## 4. Updating Order on Vega

### 4.1 Vega → Middleware (Implemented)

**Event handling** (`transactions/tasks/save_vega_event.py`):

```python
elif event_scheme.event_type == choices.EventType.UPDATE:
    transaction = transaction_models.Transaction.objects.get(
        vega_id=event_scheme.transaction.vega_id
    )
    for key, value in event_scheme.transaction.model_fields.items():
        if not key in event_scheme.transaction.relations:
            setattr(transaction, key, getattr(event_scheme, value))
    transaction.save()
```

### 4.2 Middleware → Vega (Not Implemented)

There is no PATCH or PUT method in `VegaAPIRequester`. The middleware cannot push order/donation updates back to Vega; only create operations via `POST /api/Donations`.

---

## 5. Pulling Adhoc Data from Vega & Creating Reports

### 5.1 Report Loader

```python
# imports/vega/requester/requester.py
def fetch_report_loader(self, name, from_date, to_date, **additional_parameters):
    parameters = {
        "ReportName": name,
        "FromDate": from_date,
        "ToDate": to_date,
        **additional_parameters,
    }
    return self.make_request(parameters={"params": parameters}, method="GET", ...)
```

### 5.2 Query Loader

```python
def fetch_query_loader(self, name: str):
    parameters = {"QueryName": name}
    return self.make_request(parameters={"params": parameters}, method="GET", ...)
```

### 5.3 Collectors

- **Payment Detail by Category:** `run_payment_details_collector()` — used by `python manage.py import`
- **VIP Monthly Sales:** `collect_vip_query()` — used by `import_monthly_sales_report` task

---

## 6. RecurringPayment Table (Empty)

### 6.1 Populating Logic

**Schema validator** (`transactions/api/backend/restful/schemas/schemas.py`):

```python
@classmethod
def check_relation_on_empty_value(cls, scheme, values, pk: str):
    return None if values[pk] == -1 else get_scheme_values_from_dict(scheme, values)

values["recurring_payment"] = cls.check_relation_on_empty_value(
    RecurringPaymentScheme, values, "RecurringPaymentID"
)
```

**Conclusion:** A `RecurringPayment` row is created only when Vega sends `RecurringPaymentID != -1`. Test fixtures use `-1`. The empty table indicates either (a) Vega has never sent recurring payment webhooks, (b) webhooks are not reaching the middleware, or (c) only one-off donations have been processed.

---

## 7. VIP Report Flow (import_monthly_sales_report / VIPRetentionByDonor)

### 7.1 Task Implementation

**Full task** (`vega/tasks/tasks.py`):

```python
@celery.shared_task(name="import_monthly_sales_report")
def import_monthly_sales_report():
    # Import data from VEGA
    service = VegaCollectorService(
        client_id=vega_settings.client_id,
        client_password=vega_settings.client_password
    )
    service.initialize_dependencies()
    service.run_vip_query_collector()

    # Aggregate report from VEGA data to report table
    start_date = datetime.date(2021, 8, 3)
    target_date = datetime.date.today()
    target_month_index = (target_date.year - start_date.year) * 12 + (target_date.month - start_date.month) + 1
    if target_date.day >= start_date.day:
        target_month_index += 1

    monthly_sales = (
        models.VIPMonthlySales.objects
        .filter(report_date=target_date)
        .values('attribute_1')
        .annotate(total_amount=django_models.Sum('pay_amount_any'))
        .order_by('attribute_1')
    )

    formated_data = {
        datetime.datetime.strptime(month_data["attribute_1"], "%B %y").strftime("%Y-%m"): month_data["total_amount"]
        for month_data in monthly_sales
    }

    for index in range(0, target_month_index):
        index_date = (start_date + relativedelta(months=index)).replace(day=3)
        report_index = target_month_index - index
        amount = formated_data.get(index_date.strftime("%Y-%m"), 0)
        models.VIPRetentionByDonor.objects.update_or_create(
            index=report_index,
            report_date=index_date,
            defaults={"amount": amount}
        )
```

### 7.2 VIP Collector

**collect_vip_query** (`imports/vega/services/collector.py`):

```python
def collect_vip_query(self) -> None:
    logger.info(f"Collecting query: VIP Monthly Sales Query Counts")
    responses = self._fetch_data(name="VIP Monthly Sales Query Counts", request_type="query")
    validated_records = self._validate_data(responses, schemas.VIPMonthlySalesScheme)
    return validated_records
```

**insert_vip_query_data:**

```python
def insert_vip_query_data(self, data: list[schemas.VIPMonthlySalesScheme]) -> None:
    vega_models.VIPMonthlySales.objects.filter(
        report_date=datetime.date.today()
    ).all().delete()

    for record in data:
        if "VIP ACQ " in record.attribute_1:
            record.attribute_1 = record.attribute_1.replace("VIP ACQ ","")
        vega_models.VIPMonthlySales.objects.create(**record.model_dump())
```

### 7.3 Celery Beat Schedule

**Current configuration** (`website/celery.py`):

```python
app.conf.beat_schedule = {
    # ? Executes every hour
    # "import_monthly_sales_report": {
    #     "task": "import_monthly_sales_report",
    #     "schedule": schedules.crontab(hour="*/1"),
    # },
    "collect_spreedly_transactions": {
        "task": "collect_spreedly_transactions",
        "schedule": schedules.crontab(minute='*/1'),
    },
}
```

### 7.4 Finding

The VIP report flow is implemented end-to-end, but:

- The task is **commented out** in Celery beat — it never runs automatically.
- There are **no tests** for this task or the VIP collector.
- There is **no evidence** this flow has been run successfully against a live Vega environment.

---

## 8. client_id and client_password

### 8.1 Two Credential Sources

#### Source 1: Global (Environment)

**Definition** (`website/settings/third_party/vega.py`):

```python
class VegaSettings(BaseSettings):
    client_id: str = ""
    client_password: str = ""
    donations_url: str = ""
    secret_token: str = ""

    class Config:
        env_prefix = "VEGA_"
        env_file = ".env"

vega_settings = VegaSettings()
```

**Environment variables:** `VEGA_CLIENT_ID`, `VEGA_CLIENT_PASSWORD` (from `.env` or host environment)

**Usage:**
- `import_monthly_sales_report` task
- Management command `python manage.py import`

#### Source 2: Per-Campaign (Database)

**Model** (`campaign/models.py`):

```python
client_id = encrypt(models.CharField(verbose_name=_("Client ID"), ...))
client_secret = encrypt(models.CharField(verbose_name=_("Client Secret"), ...))
```

**Usage** (`spreedly_integration/tasks/services/send_transaction_to_vega_service.py`):

```python
vega_api_client = VegaAPIRequester(
    client_password=vega_campaign.client_secret,
    client_id=vega_campaign.client_id,
    base_url=vega_campaign.api_url,
)
```

**Purpose:** Each campaign can have its own Vega API credentials for Spreedly→Vega donation posting.

### 8.2 Summary Table

| Source | Location | Variables | Used For |
|--------|----------|-----------|----------|
| Global | `.env` / `VegaSettings` | `VEGA_CLIENT_ID`, `VEGA_CLIENT_PASSWORD` | VIP report import, payment details import |
| Per-campaign | `campaign.Campaign` (Django admin) | `client_id`, `client_secret` | Spreedly→Vega donation posting |

---

## 9. Analysis Based on Sample VIP Retention Report CPA (Excel)

### 9.1 Sample Report Structure

The file *Copy of VIP Retention Report CPA JULY 2025.xlsx* was analyzed to understand the target VIP Retention report format.

**Layout:**

| Row | Content |
|-----|---------|
| 3 | Title: "VIP Retention by Donor" |
| 5 | Column headers: 1, 2, 3, … 47 (retention period months) |
| 6 | Column A: Month, B: Donors Acquired, C: After Clawback |
| 7+ | Data: Month (datetime), Donors Acquired (int), After Clawback (int), retention rates (cols 4–50) |

**Data structure:**
- **Column A (Month):** Acquisition month (e.g. 2021-08-01, 2021-09-01, …)
- **Column B (Donors Acquired):** Number of new donors that month (e.g. 9, 26, 85)
- **Column C (After Clawback):** Adjusted donor count after clawbacks
- **Columns 4–50:** Retention rate (0–1) for month 1, 2, 3, … 47 after acquisition

**Example row (Aug 2021):**
```
Month: 2021-08-01 | Donors Acquired: 9 | After Clawback: 8 | 1: 1 | 2: 0.89 | 3: 0.78 | ... | 47: 0
```

This is a **retention cohort matrix**: for each acquisition month, the report shows how many donors were acquired and what fraction was retained in months 1–47.

### 9.2 Middleware VIP Output vs Sample Report

| Aspect | Sample Report (CPA) | Middleware VIPRetentionByDonor |
|--------|---------------------|--------------------------------|
| **Structure** | 2D matrix (acquisition month × retention period) | 1D series (index × report_date → amount) |
| **Primary metric** | Retention rate (donor % retained) | Payment amount (sum of `pay_amount_any`) |
| **Columns** | Month, Donors Acquired, After Clawback, rates 1–47 | `index`, `report_date`, `amount` |
| **Data type** | Counts and ratios | Monetary totals |
| **Source** | Derived from donor-level retention logic | Sum of payments from Vega "VIP Monthly Sales Query Counts" |

### 9.3 Middleware Aggregation Logic

```python
# vega/tasks/tasks.py
monthly_sales = VIPMonthlySales.objects.filter(report_date=target_date).values('attribute_1').annotate(total_amount=Sum('pay_amount_any'))
formated_data = { month_str: total_amount for month_data in monthly_sales }
# Writes: VIPRetentionByDonor(index=report_index, report_date=index_date, amount=amount)
```

The middleware:
1. Groups `VIPMonthlySales` by `attribute_1` (month label, e.g. "August 21")
2. Sums `pay_amount_any` per month
3. Writes one row per historical month as `(index, report_date, amount)`

### 9.4 Gap Analysis

| Sample report need | Middleware output | Gap |
|--------------------|-------------------|-----|
| Donors Acquired (count) | — | No donor counts; only payment amounts |
| After Clawback | — | No clawback logic |
| Retention rates (1–47) | — | No retention rate calculation |
| Payment amounts by month | Yes (`amount` per `report_date`) | Aligned for amount data |
| 2D matrix layout | — | Different layout; middleware stores normalized rows |

**Conclusion:** The middleware provides **aggregated payment amounts by month**, which can feed the sample report as one input. It does **not** produce Donors Acquired, After Clawback, or retention rates. The sample report needs additional logic (donor counts, clawback rules, retention rate formulas), likely in another layer (e.g. Vega QueryLoader or an external reporting tool). The middleware `VIPRetentionByDonor` model is a narrow fit for the full CPA-style VIP Retention report.

---

## 10. Brief Analysis: Why No Data in Key Areas (with Code Snippets)

### 10.1 Reporting Data Pulled from Vega

**What works:** `vega_vipmonthlysales` (200K+ rows) and `vega_vipretentionbydonor` (996 rows) show data *has* been pulled when the task runs manually.

**Why gaps exist:**

**A. VIP report task not scheduled** (`website/celery.py`):

```python
app.conf.beat_schedule = {
    # ? Executes every hour
    # "import_monthly_sales_report": {          # <-- COMMENTED OUT
    #     "task": "import_monthly_sales_report",
    #     "schedule": schedules.crontab(hour="*/1"),
    # },
    "collect_spreedly_transactions": {
        "task": "collect_spreedly_transactions",
        "schedule": schedules.crontab(minute='*/1'),
    },
}
```

The VIP report task never runs on a schedule. Data exists only when run manually.

**B. Task depends on env credentials** (`vega/tasks/tasks.py`):

```python
@celery.shared_task(name="import_monthly_sales_report")
def import_monthly_sales_report():
    service = VegaCollectorService(
        client_id=vega_settings.client_id,      # From VEGA_CLIENT_ID
        client_password=vega_settings.client_password  # From VEGA_CLIENT_PASSWORD
    )
    service.initialize_dependencies()
    service.run_vip_query_collector()
    # ...
```

If `VEGA_CLIENT_ID` or `VEGA_CLIENT_PASSWORD` are empty or invalid, Vega API calls fail and no data is pulled.

---

### 10.2 Order Updates in Vega Triggered by the Middleware

**Why there is no such data:** The middleware has no update endpoint for Vega. Only create is supported.

**VegaAPIRequester** (`imports/vega/requester/requester.py`):

```python
# region            -----Public Methods-----
def send_transaction(self, transaction_data: dict) -> dict:
    postfix = "/api/Donations"
    return self.make_request(..., method="POST", ...)   # POST only - create

def fetch_report_loader(self, name, from_date, to_date, **additional_parameters):
    return self.make_request(..., method="GET", ...)

def fetch_query_loader(self, name: str):
    return self.make_request(..., method="GET", ...)
# endregion
```

There is no `PATCH`, `PUT`, or `update_transaction` method. The middleware cannot push order/donation updates to Vega.

---

### 10.3 Recurring Payment Transactions Triggered by the Middleware

**Why `transactions_recurringpayment` is empty:**

**A. RecurringPayment only created when `RecurringPaymentID != -1`** (`transactions/api/backend/restful/schemas/schemas.py`):

```python
@classmethod
def check_relation_on_empty_value(cls, scheme, values, pk: str):
    return None if values[pk] == -1 \           # -1 => skip, no RecurringPayment
        else get_scheme_values_from_dict(scheme, values)

values["recurring_payment"] = cls.check_relation_on_empty_value(
    RecurringPaymentScheme, values, "RecurringPaymentID"
)
```

If Vega sends `RecurringPaymentID: -1`, `recurring_payment` is set to `None` and no `RecurringPayment` row is created.

**B. Only processed when webhook payload passes validation** (`transactions/tasks/save_vega_event.py`):

```python
if event_scheme.transaction.recurring_payment:   # Only if not None
    recurring_payment, _ = transaction_models.RecurringPayment.objects.update_or_create(
        **event_scheme.transaction.recurring_payment.model_dump()
    )
    transaction.recurring_payment = recurring_payment
```

DB snapshot: *"transactions_rawvegawebhook: 306 from Sandbox for recurring payment testing. Correlating records in Vega have all failed."* — webhooks are received, but correlation/validation fails, so `event_scheme` may never reach this block, or Vega may consistently send `RecurringPaymentID: -1`.

**Summary:**

| Area | Root Cause (with code reference) |
|------|----------------------------------|
| Reporting pull | Task commented out in Celery beat; env credentials required |
| Order updates to Vega | No PATCH/PUT in `VegaAPIRequester`; only `send_transaction` (POST) exists |
| RecurringPayment (Vega→MW) | `RecurringPaymentID == -1` skips creation; webhook correlation fails |

---

## Appendix: Recommendations

1. **VIP Report:** Uncomment `import_monthly_sales_report` in Celery beat (or schedule via another mechanism) and add tests.
2. **RecurringPayment:** Confirm Vega webhook configuration and that recurring events include valid `RecurringPaymentID` values.
3. **Order Update to Vega:** If needed, implement a PATCH/PUT endpoint in Vega and add support in `VegaAPIRequester`.
4. **Validation:** Run the VIP flow manually with valid credentials and inspect `VIPMonthlySales` and `VIPRetentionByDonor` tables.
