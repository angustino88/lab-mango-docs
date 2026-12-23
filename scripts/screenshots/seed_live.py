"""Live values: agent status, sensor readings and device events. Run last (and again before a new capture):
python manage.py shell < seed_live.py   (throwaway database only)
"""

import json
import math
import random
import uuid
from datetime import timedelta
from decimal import Decimal

from django.apps import apps
from django.conf import settings
from django.utils import timezone

from core.labs.features.telemetry.application.ingest import IngestOperation, IngestReading, ingest_samples

assert settings.DEBUG, "Refusing to run outside a local development backend."
g = {m.__name__: m for m in apps.get_models()}.__getitem__
rnd, now = random.Random(3), timezone.now()
g("ComputingActivity").objects.exclude(status="offline").update(last_agent_report_at=now)
g("AgentIdentity").objects.update(last_seen_at=now)

config = json.load(open("telemetry_channels.json"))
g("ChannelTargetBinding").objects.update(valid_from=now - timedelta(days=2))
g("GatewayScopeBinding").objects.update(valid_from=now - timedelta(days=2))
BASE = {"power_w": 640, "temperature_c": 22.4, "humidity_percent": 46}
SWING = {"power_w": 190, "temperature_c": 1.6, "humidity_percent": 5}
operations = []
for minutes in range(60 * 22, -1, -10):
    when, by_device = now - timedelta(minutes=minutes), {}
    for i, (device, channel, metric) in enumerate(config["channels"]):
        value = BASE[metric] - i * 60 * (metric == "power_w") + SWING[metric] * math.sin(minutes / 170 + i)
        value += rnd.uniform(-0.06, 0.06) * SWING[metric]
        by_device.setdefault(device, []).append(IngestReading(channel_id=channel, value=Decimal(f"{value:.1f}")))
    for device, readings in by_device.items():
        operations.append(IngestOperation(device, uuid.uuid4(), when, tuple(readings), 1))
statuses = {}
for start in range(0, len(operations), 200):
    for r in ingest_samples(gateway_equipment_id=config["gateway"], operations=operations[start : start + 200]).results:
        statuses[r.status + (r.errors[0]["code"] if r.errors else "")] = statuses.get(r.status, 0) + 1

Event, Connection = g("MonitoringEvent"), g("DeviceConnection")
hosts = [a.equipment for a in g("EquipmentAssignment").objects.filter(role="host", unassigned_at=None).select_related("equipment")]
Connection.objects.all().delete()
Event.objects.all().delete()
g("DeviceObservationCursor").objects.all().delete()
if hosts:
    for n, pc in enumerate(hosts):
        generation = uuid.uuid4()
        g("DeviceObservationCursor").objects.create(
            computing=pc, collector_key="usb", generation_key=generation, sequence=1, is_current=True,
            last_collected_at=now, last_received_at=now,
        )  # fmt: skip
        devices = [e for e in g("Equipment").objects.filter(kind__category__name__in=("Networking", "Debugging")).order_by("pk")[n * 2 : n * 2 + 2]]
        for k, device in enumerate(devices):
            matched = (n + k) % 5 != 3
            Connection.objects.create(
                computing=pc, equipment=device if matched else None, collector_key="usb", observation_key=f"usb-{k}",
                generation_key=generation, name=device.name, serial_number=device.serial_number, interface_name=f"USB {k + 1}",
                state="disconnected" if (n, k) == (1, 0) else "connected", match_status="matched" if matched else "unmatched",
                observed_at=now, received_at=now, first_seen_at=now - timedelta(days=20), sequence=1,
            )  # fmt: skip
            for m, action in enumerate(("device_inserted", "device_status_changed", "device_removed")[: 1 + (n + k) % 3]):
                when = now - timedelta(hours=2 + n * 3 + k, minutes=40 * m)
                Event.objects.create(
                    agent_id="1", event_id=uuid.uuid4(), reported_at=when, computer=pc, occurred_at=when, action=action,
                    subject_type="device", subject_id=device.serial_number, subject_name=device.name,
                )  # fmt: skip
# The app shows usernames: replace the stub ones. Only now, because the first sign-in finds the account by its stub name.
for user in g("User").objects.filter(username__startswith="stub."):
    old, user.username = user.username, user.email.split("@")[0]
    user.save(update_fields=["username"])
    for model in ("LabSessionLog", "ComputingActivity"):
        g(model).objects.filter(remote_user=old).update(remote_user=user.username)
# One person sees the welcome window; approvers and others do not.
g("UserOnboardingTrack").objects.filter(user__username="ella.lindqvist").delete()
print("readings", statuses, "connections", Connection.objects.count(), "events", Event.objects.count())
