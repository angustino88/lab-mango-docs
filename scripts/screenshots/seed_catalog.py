"""Sample catalog, history and people for the documentation screenshots.

Run inside a THROWAWAY backend checkout and database, after `tools.stubs ... scenario setup`, `seed_reference_models` and
`room seed`:  python manage.py shell < seed_catalog.py
Everything here is made up. It uses the ORM for what the API cannot create (catalogs and the past).
"""

import random
from datetime import datetime, timedelta

from django.apps import apps
from django.conf import settings
from django.db.models import Value
from django.db.models.functions import Replace
from django.utils import timezone

assert settings.DEBUG, "Refusing to run outside a local development backend."
rnd = random.Random(7)
MODELS = {m.__name__: m for m in apps.get_models()}
g = MODELS.__getitem__
now = timezone.now()
today = timezone.localtime().replace(minute=0, second=0, microsecond=0)
day = lambda d, h, m=0: (today + timedelta(days=d)).replace(hour=h, minute=m)  # noqa: E731

# People -----------------------------------------------------------------------------------------------------------
U = {}
KEYS = ("alice", "carol", "adam", "dave", "ivy", "nora", "olivia", "eddie", "ella", "paul", "priya", "sam", "fiona")
for user in g("User").objects.all():  # rerun-safe: usernames change from stub.<key> to <first>.<last> at the end
    key = user.username.removeprefix("stub.").split(".")[0]
    if key not in KEYS:
        continue
    U[key] = user
    user.email = (user.display_name or user.username).lower().replace(" ", ".") + "@example.com"
    user.save(update_fields=["email"])
    for track in ("member_v1", "coord_v1", "finance_v1", "admin_v1"):
        g("UserOnboardingTrack").objects.update_or_create(user=user, track_key=track, defaults={"status": "dismissed"})

# Reference data ---------------------------------------------------------------------------------------------------
dept = [g("Department").objects.get_or_create(name=n)[0] for n in ("Radar Systems", "Body Electronics")]
country = g("Country").objects.get_or_create(code="DE", defaults={"name": "Germany"})[0]
city = g("City").objects.get_or_create(name="Stuttgart", country=country)[0]
building = g("Building").objects.get_or_create(name="Building 4", defaults={"city": city})[0]
groups = [g("BenchGroup").objects.get_or_create(name=n)[0] for n in ("HIL testing", "Hardware bring-up")]
btype = [g("BenchType").objects.get_or_create(name=n)[0] for n in ("HIL bench", "Workbench")]
projects = [g("LabProject").objects.get(project_name="Radar ECU")]
projects[0].code = "RAD-01"
projects[0].save()
for name, code in (("Parking Assist", "PAS-02"), ("Door Control Unit", "DCU-03"), ("Gateway Gen 3", "GWY-04")):
    projects.append(g("LabProject").objects.get_or_create(code=code, defaults={"project_name": name})[0])

# The stub seeds use their own categories; move their kinds to the shipped ones (the Equipment menu).
SHIPPED = {
    "STUB Computing": "Computing", "Computer": "Computing", "Server": "Computing", "Bus interface": "Networking",
    "Network switch": "Networking", "Patch panel": "Networking", "Console server": "Networking",
    "Debugger": "Debugging", "Development board": "Sample", "Device under test": "Sample",
    "Docking station": "Accessory", "Keyboard": "Accessory", "Mouse": "Accessory",
    "Electronic load": "Instrument", "HIL system": "Laboratory", "Multimeter": "Instrument",
    "Oscilloscope": "Instrument", "Signal generator": "Instrument", "Power distribution": "Power",
    "Power supply": "Power", "UPS": "Power",
}  # fmt: skip
Category, Kind = g("EquipmentCategory"), g("EquipmentKind")
for old, new in SHIPPED.items():
    source = Category.objects.filter(name=old).first()
    if source is None:
        continue
    for kind in Kind.objects.filter(category=source):
        kind.name = kind.name.replace("STUB ", "")
        same = Kind.objects.filter(category__name=new, name=kind.name).exclude(pk=kind.pk).first()
        if same:
            g("Equipment").objects.filter(kind=kind).update(kind=same)
            kind.delete()
        else:
            kind.category = Category.objects.get(name=new)
            kind.save()
    Category.objects.filter(pk=source.pk).update(active=False)

# Spaces -----------------------------------------------------------------------------------------------------------
for model in ("Room", "Station", "Bench", "Equipment"):
    rows = g(model).objects.all()
    rows.update(sku=Replace("sku", Value("STUB-ROOM-"), Value("LAB-")))
    rows.update(sku=Replace("sku", Value("STUB-"), Value("LAB-")))
Room, Station, Bench, Equipment = g("Room"), g("Station"), g("Bench"), g("Equipment")
main = Room.objects.order_by("pk").first()
hil = Room.objects.get_or_create(
    sku="LAB-HIL-ROOM", defaults={"name": "HIL Test Room", "length_m": 8, "width_m": 6, "layout_rows": 2, "layout_columns": 3}
)[0]
for room in (main, hil):
    room.building, room.city, room.country, room.owner, room.department = building, city, country, U["carol"], dept[0]
    room.floor, room.max_occupancy = "2", 12
    room.save()
st_type = g("StationType").objects.get(name="Lab workbench")
for number, bench in enumerate(Bench.objects.filter(setup_location=None).order_by("pk"), 1):
    station = Station.objects.get_or_create(
        sku=f"LAB-HIL-ST-{number}",
        defaults={"name": f"HIL station {number}" if number < 3 else "Rework station", "room": hil, "type": st_type},
    )[0]
    bench.setup_location = station
    bench.save()
Station.objects.update(owner=U["carol"], department=dept[0])
for bench in Bench.objects.all():
    is_hil = "HIL" in bench.name
    bench.bench_group, bench.type = groups[0 if is_hil else 1], btype[0 if is_hil else 1]
    bench.owner, bench.department = U["carol"], dept[0 if is_hil else 1]
    bench.save()
workbench = Bench.objects.get(name="Workbench A")
workbench.owner = U["alice"]
workbench.save()

# Equipment details ------------------------------------------------------------------------------------------------
makers = {}
for name in ("Vector", "Lauterbach", "SEGGER", "Rigol", "Keysight", "Dell", "Cisco"):
    makers[name] = g("EquipmentManufacturer").objects.get_or_create(name=name)[0]
MAKER = (("VN", "Vector"), ("VT ", "Vector"), ("TRACE32", "Lauterbach"), ("J-Link", "SEGGER"), ("DP831", "Rigol"),
         ("oscilloscope", "Keysight"), ("Waveform", "Keysight"), ("PC", "Dell"), ("server", "Dell"), ("switch", "Cisco"))  # fmt: skip
for index, item in enumerate(Equipment.objects.order_by("pk")):
    item.serial_number = f"SN-{26000 + index * 37}"
    item.owner, item.department = U["carol"], dept[index % 2]
    maker = next((makers[m] for text, m in MAKER if text in item.name), None)
    if maker:
        item.manufacturer = maker
    if item.kind.category.name == "Instrument":
        item.calibration_required, item.calibration_interval_months = True, 12
    item.save()

# Benches with a computer: agents keep the live status, so only those show on the Dashboard ------------------------
hosts = {}
Assignment = g("EquipmentAssignment")
for a in Assignment.objects.filter(bench__isnull=False, unassigned_at=None, equipment__name__iregex=r"(\mPC|Laptop)"):
    a.role = "host"
    a.save()
    hosts[a.bench] = a.equipment
NAMES = {}
for n, (bench, pc) in enumerate(sorted(hosts.items(), key=lambda x: x[0].pk), 1):
    if not pc.name.startswith("PC-"):
        pc.name = f"PC-LAB-{n:02d}"
        pc.save()
    g("ComputingProfile").objects.update_or_create(
        equipment=pc,
        defaults={"hostname": pc.name.lower(), "ip_address": f"10.20.4.{10 + n}", "os_name": "Windows 11 Enterprise"},
    )
states = ["free", "active", "free", "inactive", "free", "active", "free"]
people = [U[k] for k in ("alice", "dave", "olivia", "eddie", "ella", "carol")]
for (bench, pc), state in zip(sorted(hosts.items(), key=lambda x: x[0].pk), states, strict=False):
    who = people[pc.pk % 6] if state in ("active", "inactive") else None
    g("ComputingActivity").objects.update_or_create(
        computing=pc,
        defaults={
            "status": state, "last_agent_report_at": now,
            "inactive_at": now - timedelta(minutes=25) if state == "inactive" else None,
            "offline_at": now - timedelta(hours=3) if state == "offline" else None,
            "remote_user": who.username if who else "", "remote_user_display_name": who.display_name if who else "",
        },
    )  # fmt: skip

# Eight weeks of finished bookings and logins ----------------------------------------------------------------------
Booking, Log = g("BenchBooking"), g("LabSessionLog")
REASONS = ("Regression run", "Flash and smoke test", "CAN trace review", "Sensor calibration", "Power cycling test",
           "Firmware bring-up", "Diagnostics check", "Boot time test")  # fmt: skip
code = 1000
for d in range(-56, 0) if not Log.objects.exists() else ():
    if day(d, 9).weekday() > 4:
        continue
    for bench in Bench.objects.order_by("pk"):
        for start in (8, 11, 14, 17):
            if rnd.random() > (0.62 if bench in hosts else 0.3):
                continue
            who, code = rnd.choice(people + people[:2]), code + 7
            begin = day(d, start, rnd.choice((0, 30)))
            end = begin + timedelta(hours=rnd.choice((1, 1.5, 2, 2.5)))
            status = rnd.choices(("completed", "cancelled", "expired"), (88, 6, 6))[0]
            row = Booking(
                bench=bench, creator=who, requester=who, starts_at=begin, ends_at=end, status=status,
                approval_status="approved", project=rnd.choice(projects), reason=rnd.choice(REASONS),
                booking_code=f"{code:06d}", completed_at=end if status == "completed" else None,
                cancellation_reason="Plans changed" if status == "cancelled" else "",
            )  # fmt: skip
            Booking.objects.bulk_create([row])
            Booking.objects.filter(pk=row.pk).update(created=begin - timedelta(days=2))
            if status == "completed" and bench in hosts:
                login = begin + timedelta(minutes=rnd.randint(1, 8))
                Log.objects.create(
                    agent_id="1", event_id=__import__("uuid").uuid4(), reported_at=end, login_time=login,
                    logout_time=end - timedelta(minutes=rnd.choice((0, 5, 10))), computing_equipment=hosts[bench],
                    host_name=hosts[bench].name.lower(), remote_user=who.username,
                    remote_user_display_name=who.display_name, booking_code=row.booking_code, access_type="booked",
                    booking=row, bench=bench, user=who, active_duration_seconds=int((end - login).total_seconds() * 0.7),
                )  # fmt: skip

# License catalog --------------------------------------------------------------------------------------------------
for name, vendor in (("CANoe", "Vector"), ("CANape", "Vector"), ("TRACE32 PowerView", "Lauterbach"), ("MATLAB", "MathWorks")):
    v = g("LicenseVendor").objects.get_or_create(name=vendor)[0]
    g("LicenseProduct").objects.get_or_create(name=name, defaults={"vendor": v})
g("LicenseCategory").objects.get_or_create(name="Test software")
for name in ("Annual subscription", "Perpetual"):
    g("LicenseType").objects.get_or_create(name=name)

# Service Desk catalog ---------------------------------------------------------------------------------------------
for n, name in enumerate(("Bench problem", "Equipment problem", "Software and licenses", "Access"), 1):
    g("TicketCategory").objects.get_or_create(name=name, defaults={"code": name[:4].upper().strip() + str(n), "sort_order": n})
for name, color in (("hardware", "#c2410c"), ("network", "#1d4ed8"), ("waiting for part", "#7c3aed")):
    g("TicketLabel").objects.get_or_create(name=name, defaults={"color_hex": color})
# The app shows usernames: replace the stub ones. Sign-in keeps working, it is bound to the Entra object id.
for key, user in U.items():
    old, user.username = user.username, user.email.split("@")[0]
    user.save(update_fields=["username"])
    Log.objects.filter(remote_user=old).update(remote_user=user.username)
    g("ComputingActivity").objects.filter(remote_user=old).update(remote_user=user.username)
print("hosts", {b.name: p.name for b, p in hosts.items()}, "bookings", Booking.objects.count(), "logs", Log.objects.count())
