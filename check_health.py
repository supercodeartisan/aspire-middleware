#!/usr/bin/env python
"""
Comprehensive health check for Aspire Middleware
Run: python check_health.py
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'website.settings')
django.setup()

from django.db import connection
from django.utils import timezone
from datetime import timedelta
from spreedly_integration.models import RawTransaction, Transaction
from alert.models import Alert
from campaign.models import Campaign
from transactions.models import Event, RawVegaWebhook
from django_celery_results.models import TaskResult
from celery import current_app

print("=" * 60)
print("ASPIRE MIDDLEWARE HEALTH CHECK")
print("=" * 60)
print(f"Check Time: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# 1. Database Connection
try:
    connection.ensure_connection()
    print("✅ Database: Connected")
except Exception as e:
    print(f"❌ Database: FAILED - {e}")
    sys.exit(1)

# 2. Recent Activity (24 hours)
hours_24_ago = timezone.now() - timedelta(hours=24)

print("\n📊 Activity (Last 24 Hours):")
print("-" * 60)

# Spreedly transactions
raw_count = RawTransaction.objects.filter(created_at__gte=hours_24_ago).count()
parsed_count = Transaction.objects.filter(raw__created_at__gte=hours_24_ago).count()
vega_sent = Transaction.objects.filter(
    vega_raw_transaction__isnull=False,
    raw__created_at__gte=hours_24_ago
).count()
vega_failed = Transaction.objects.filter(
    vega_raw_transaction__isnull=True,
    raw__created_at__gte=hours_24_ago
).exclude(raw__created_at__lt=hours_24_ago).count()

print(f"  Raw Transactions: {raw_count}")
print(f"  Parsed Transactions: {parsed_count}")
print(f"  ✅ Sent to Vega: {vega_sent}")
print(f"  ❌ Failed to Vega: {vega_failed}")

# Vega webhooks
vega_webhooks = RawVegaWebhook.objects.filter(created_at__gte=hours_24_ago).count()
vega_events = Event.objects.filter(created_at__gte=hours_24_ago).count()
print(f"  Vega Webhooks: {vega_webhooks}")
print(f"  Vega Events: {vega_events}")

# 3. Recent Errors
alert_count = Alert.objects.filter(created_at__gte=hours_24_ago).count()
print(f"\n⚠️  Recent Alerts: {alert_count}")
if alert_count > 0:
    recent_alerts = Alert.objects.filter(created_at__gte=hours_24_ago).order_by('-created_at')[:5]
    for alert in recent_alerts:
        print(f"  - {alert.created_at.strftime('%Y-%m-%d %H:%M')}: {alert.details[:80]}...")

# 4. Campaign Configuration
campaigns = Campaign.objects.all()
print(f"\n📋 Campaigns: {campaigns.count()} total")
for campaign in campaigns:
    issues = []
    if not campaign.spreedly_environment_key:
        issues.append("Spreedly Env Key")
    if not campaign.spreedly_environment_secret:
        issues.append("Spreedly Secret")
    if not campaign.api_url:
        issues.append("Vega API URL")
    if not campaign.client_id:
        issues.append("Vega Client ID")
    if not campaign.client_secret:
        issues.append("Vega Client Secret")
    
    status = "✅" if not issues else "❌"
    print(f"  {status} {campaign.name}: {', '.join(issues) if issues else 'OK'}")

# 5. Celery Status
try:
    inspect = current_app.control.inspect()
    active_workers = inspect.active()
    worker_count = len(active_workers) if active_workers else 0
    print(f"\n🔄 Celery Workers: {worker_count} active")
    
    if worker_count == 0:
        print("  ⚠️  WARNING: No Celery workers running!")
except Exception as e:
    print(f"\n❌ Celery: Cannot connect - {e}")

# 6. Recent Task Results
try:
    task_success = TaskResult.objects.filter(
        status='SUCCESS',
        date_created__gte=hours_24_ago
    ).count()
    task_failure = TaskResult.objects.filter(
        status='FAILURE',
        date_created__gte=hours_24_ago
    ).count()
    print(f"\n📦 Celery Tasks (Last 24h):")
    print(f"  ✅ Success: {task_success}")
    print(f"  ❌ Failed: {task_failure}")
    
    if task_failure > 0:
        failed_tasks = TaskResult.objects.filter(
            status='FAILURE',
            date_created__gte=hours_24_ago
        ).order_by('-date_created')[:3]
        print(f"\n  Recent Failures:")
        for task in failed_tasks:
            print(f"    - {task.task_name}: {task.result[:100] if task.result else 'No details'}")
except Exception as e:
    print(f"\n⚠️  Cannot check task results: {e}")

# 7. Latest Transactions
print(f"\n📝 Latest Transactions:")
print("-" * 60)
latest_raw = RawTransaction.objects.select_related('campaign').order_by('-created_at')[:5]
for rt in latest_raw:
    parsed = "✅" if hasattr(rt, 'parsed_spreedly') else "⏳"
    vega = "✅" if hasattr(rt, 'parsed_spreedly') and rt.parsed_spreedly.vega_raw_transaction else "❌"
    campaign_name = rt.campaign.name if rt.campaign else "No Campaign"
    print(f"  {parsed} {vega} {rt.created_at.strftime('%Y-%m-%d %H:%M')} - Campaign: {campaign_name}")

# 8. Summary
print("\n" + "=" * 60)
issues_found = []
if vega_failed > 0:
    issues_found.append(f"{vega_failed} transactions failed to sync to Vega")
if alert_count > 0:
    issues_found.append(f"{alert_count} alerts in last 24h")
try:
    if worker_count == 0:
        issues_found.append("No Celery workers running")
except:
    pass

if issues_found:
    print("⚠️  ISSUES DETECTED:")
    for issue in issues_found:
        print(f"  - {issue}")
    print("\n  Review details above and check logs for more information.")
else:
    print("✅ SYSTEM HEALTHY")
    print("\n  All systems operational. No issues detected.")
print("=" * 60)
