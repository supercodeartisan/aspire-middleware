# Quick Log Check Commands

**Purpose:** Fast commands to check what's working and what's not

---

## 🚀 Quick Start (Copy/Paste These)

### 1. Check Application Status

#### Local (PowerShell)
```powershell
# Check if running
netstat -ano | findstr :8000

# Test API
curl http://localhost:8000/docs
```

#### Docker
```bash
# Check containers
docker compose ps

# Check logs
docker compose logs --tail 50 back
```

#### EC2
```bash
# Check if running
ps aux | grep uvicorn
# OR
sudo docker ps | grep aspire-back
```

---

### 2. Run Health Check Script

```bash
cd "c:\Users\a\Desktop\aspire\aspire\aspire-middleware"
python check_health.py
```

**This will show:**
- ✅ Database connection
- 📊 Recent transactions (last 24h)
- ⚠️ Recent errors/alerts
- 📋 Campaign configuration status
- 🔄 Celery worker status
- 📦 Task success/failure rates

---

### 3. Check Database for Evidence

#### Open Django Shell
```bash
python manage.py shell
```

#### Check Recent Activity
```python
from spreedly_integration.models import RawTransaction, Transaction
from alert.models import Alert
from django.utils import timezone
from datetime import timedelta

# Last 24 hours
recent = timezone.now() - timedelta(hours=24)

# Counts
print(f"Raw Transactions: {RawTransaction.objects.filter(created_at__gte=recent).count()}")
print(f"Parsed Transactions: {Transaction.objects.filter(raw__created_at__gte=recent).count()}")
print(f"Sent to Vega: {Transaction.objects.filter(vega_raw_transaction__isnull=False, raw__created_at__gte=recent).count()}")
print(f"Failed: {Transaction.objects.filter(vega_raw_transaction__isnull=True, raw__created_at__gte=recent).count()}")
print(f"Alerts: {Alert.objects.filter(created_at__gte=recent).count()}")

# Recent alerts
for alert in Alert.objects.filter(created_at__gte=recent).order_by('-created_at')[:5]:
    print(f"\n{alert.created_at}: {alert.details[:200]}")
```

---

### 4. Check Log Files

#### Local (PowerShell)
```powershell
# Application errors
Get-Content ".\errors.log" -Tail 30

# Celery logs
Get-Content ".\celery.log" -Tail 30

# Search for errors
Select-String -Path ".\errors.log" -Pattern "ERROR|Exception" | Select-Object -Last 10
```

#### Docker
```bash
# Application logs
docker compose logs --tail 100 back | grep -i "error\|exception"

# Celery logs
docker compose logs --tail 100 celery | grep -i "error\|exception"

# All logs
docker compose logs --tail 50
```

#### EC2
```bash
# If using systemd
sudo journalctl -u aspire-middleware -n 100 --no-pager

# If using Docker
sudo docker logs --tail 100 aspire-back

# Search for errors
sudo docker logs aspire-back 2>&1 | grep -i "error\|exception" | tail -20
```

---

### 5. Check Celery Tasks

#### Using Flower (Web UI)
Open: http://localhost:5555

#### Using Django Shell
```python
from django_celery_results.models import TaskResult
from django.utils import timezone
from datetime import timedelta

# Recent tasks
recent = timezone.now() - timedelta(hours=24)
tasks = TaskResult.objects.filter(date_created__gte=recent).order_by('-date_created')[:10]

for task in tasks:
    status = "✅" if task.status == "SUCCESS" else "❌"
    print(f"{status} {task.task_name}: {task.status}")
    if task.status == "FAILURE":
        print(f"  Error: {task.result[:200]}")
```

---

### 6. Check Specific Issues

#### Transactions Not Appearing?
```python
# Check last raw transaction
from spreedly_integration.models import RawTransaction
last = RawTransaction.objects.order_by('-created_at').first()
if last:
    print(f"Last transaction: {last.created_at}")
    print(f"Has parsed: {hasattr(last, 'parsed_spreedly')}")
else:
    print("No transactions found!")
```

#### Transactions Not Syncing to Vega?
```python
# Check failed transactions
from spreedly_integration.models import Transaction
failed = Transaction.objects.filter(vega_raw_transaction__isnull=True).select_related('raw', 'raw__campaign')[:5]

for tx in failed:
    print(f"Transaction {tx.pk}:")
    print(f"  Created: {tx.raw.created_at}")
    print(f"  Campaign: {tx.raw.campaign.name if tx.raw.campaign else 'None'}")
    if tx.raw.campaign:
        print(f"  Has Vega Config: {bool(tx.raw.campaign.api_url)}")
```

#### Celery Not Working?
```bash
# Check if worker is running
ps aux | grep celery
# OR
docker compose ps celery

# Check worker logs
docker compose logs celery | tail -50
```

---

## 📋 Evidence Checklist

Use this to systematically check what's working:

- [ ] **Application Running?**
  - `curl http://localhost:8000/docs` returns 200
  - `curl http://localhost:8000/django/admin` returns 200

- [ ] **Database Connected?**
  - `python check_health.py` shows "✅ Database: Connected"

- [ ] **Recent Activity?**
  - `python check_health.py` shows transactions in last 24h

- [ ] **No Errors?**
  - `python check_health.py` shows 0 alerts
  - Log files show no ERROR/Exception

- [ ] **Campaigns Configured?**
  - `python check_health.py` shows all campaigns with ✅

- [ ] **Celery Working?**
  - `python check_health.py` shows workers active
  - Flower UI accessible at http://localhost:5555

- [ ] **Transactions Flowing?**
  - Raw transactions being created
  - Transactions being parsed
  - Transactions being sent to Vega

---

## 🔍 What to Look For

### ✅ Working Indicators

- Recent `RawTransaction` records in database
- Recent `Transaction` records (parsed)
- `Transaction.vega_raw_transaction` field populated (sent to Vega)
- No recent `Alert` records
- Celery tasks showing "SUCCESS" status
- Log files show normal operation

### ❌ Not Working Indicators

- No recent transactions (webhooks not received)
- Transactions exist but `vega_raw_transaction` is NULL (sync failed)
- Many `Alert` records
- Celery tasks showing "FAILURE" status
- Log files show ERROR/Exception messages
- No Celery workers running

---

**Run `python check_health.py` first - it gives you a complete overview!**
