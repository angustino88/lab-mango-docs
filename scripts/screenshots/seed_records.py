"""Create the sample records through the app's own API, signed in as each stub persona.

python seed_records.py [group ...]   (backend on :8000 and the stub issuer on :8765; throwaway database only)
"""

import io
import json
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import UTC, datetime, timedelta, timezone

API, ISSUER = "http://127.0.0.1:8000", "http://127.0.0.1:8765"
LOCAL = timezone(timedelta(hours=7))  # the backend's TIME_ZONE
NOW = datetime.now(LOCAL)
TOKENS: dict[str, str] = {}
failed = 0


def at(days, hour=0, minute=0):
    return (NOW + timedelta(days=days)).replace(hour=hour, minute=minute, second=0, microsecond=0).isoformat()


def day(days):
    return (NOW + timedelta(days=days)).date().isoformat()


def send(url, body=None, headers=None, method=None):
    data = body if isinstance(body, bytes) else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json", **(headers or {})})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=30) as r:
        raw = r.read()
        send.etag = r.headers.get("ETag")
        return json.loads(raw) if raw else {}


def call(who, method, path, body=None, files=None, quiet=False):
    global failed
    headers = {"Authorization": f"Bearer {auth(who)}", "Idempotency-Key": str(uuid.uuid4())}
    if files is not None:
        edge = uuid.uuid4().hex
        out = b""
        for k, v in (body or {}).items():
            out += f'--{edge}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        name, kind, raw = files
        out += f'--{edge}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: {kind}\r\n\r\n'.encode()
        body, headers["Content-Type"] = out + raw + f"\r\n--{edge}--\r\n".encode(), f"multipart/form-data; boundary={edge}"
    parts = path.split("/")  # "", labs, requisitions, <id>, ...: writes need the version that was read
    if method != "GET" and parts[2:3] == ["requisitions"] and len(parts) > 4:
        try:
            send(f"{API}/api/labs/requisitions/{parts[3]}", None, {"Authorization": headers["Authorization"]}, "GET")
            headers["If-Match"] = send.etag or "*"
        except urllib.error.HTTPError:
            pass
    try:
        r = send(API + "/api" + path, body if body is not None or method == "GET" else {}, headers, method)
        return r.get("data", r) if isinstance(r, dict) else r
    except urllib.error.HTTPError as e:
        call.error = e.read().decode()
        if not quiet:
            failed += 1
            print("FAIL", who, method, path, e.code, call.error[:600])
        return None


from PIL import Image, ImageDraw  # noqa: E402
from tools.stubs import entra  # noqa: E402  (run from the backend checkout: PYTHONPATH=.)
from tools.stubs.common import load_personas  # noqa: E402

ISSUER_KEY, PERSONAS, ACCESS = entra.StubIssuer.load(), load_personas(), {}


def auth(who):
    if who not in ACCESS:
        saved = entra._session_file(who)
        if saved.exists() and time.time() - saved.stat().st_mtime < 240:  # reuse: sign-ins are rate limited
            ACCESS[who] = json.loads(saved.read_text())["access"]
            return ACCESS[who]
        result = entra.login(ISSUER_KEY, PERSONAS.get(who))
        while result.status == 429:
            time.sleep(15)
            result = entra.login(ISSUER_KEY, PERSONAS.get(who))
        ACCESS[who] = result.data["access"]
    return ACCESS[who]


def rows(who, path):
    r = call(who, "GET", path)
    return r.get("items", r.get("results", [])) if isinstance(r, dict) else (r or [])


PDF = b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj 3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"  # fmt: skip
EUR = lambda amount: {"amount": f"{amount:.2f}", "currency": "EUR"}  # noqa: E731
ID = {who: call(who, "GET", "/users/me")["id"] for who in ("alice", "dave", "carol", "olivia", "eddie", "ella", "adam", "paul", "sam", "fiona")}  # fmt: skip

only = set(sys.argv[1:])
want = lambda part: not only or part in only  # noqa: E731
benches = {b["name"]: b["id"] for b in rows("adam", "/labs/benches?page_size=100")}
equipment = {}
for page in (1, 2):
    for e in rows("adam", f"/labs/equipment?page_size=50&page={page}"):
        equipment.setdefault(e["name"], []).append(e)
stations = {s["name"]: s["id"] for s in rows("adam", "/labs/stations?page_size=100")}
rooms = {r["name"]: r["id"] for r in rows("adam", "/labs/rooms?page_size=100")}
projects = [p["id"] for p in rows("alice", "/labs/bench-bookings/reference-data/projects")]
print(list(benches), list(rooms), len(equipment), projects)

if want("bookings"):
    B = list(benches)

    def book(who, bench, d, start, hours, reason, p=0):
        h, m = divmod(int(start * 60), 60)
        body = {
            "bench_id": benches[bench], "starts_at": at(d, h, m), "reason": reason, "project_id": projects[p],
            "ends_at": (datetime.fromisoformat(at(d, h, m)) + timedelta(hours=hours)).isoformat(),
        }  # fmt: skip
        return call(who, "POST", "/labs/bench-bookings", body)

    book("alice", "HIL Bench 1", 0, 13, 2, "Radar regression run")
    book("dave", "HIL Bench 1", 0, 16, 1.5, "Flash new firmware", 2)
    book("alice", "HIL Bench 1", 1, 9, 2, "CAN trace review")
    book("ella", "HIL Bench 1", 1, 13, 3, "Gateway smoke test", 3)
    book("eddie", "HIL Bench 1", 2, 10, 2, "Door lock timing", 2)
    book("alice", "HIL Bench 1", 2, 14, 1.5, "Sensor calibration")
    book("alice", "HIL Bench 2", 1, 13, 6, "Endurance test", 1)
    book("dave", "HIL Bench 2", 2, 9, 5, "Power cycling test", 2)
    book("olivia", "HIL Bench 2", 5, 8, 8, "Overnight soak set-up", 3)
    book("eddie", "Workbench A", 0, 14, 2, "Board bring-up", 2)
    book("dave", "Workbench B", 1, 10, 2, "Harness check", 1)
    long = book("alice", "Workbench B", 6, 8, 6, "Thermal test", 1)
    long2 = book("alice", "HIL Bench 2", 7, 9, 7, "Long run", 0)
    if long:
        call("carol", "POST", f"/labs/bench-bookings/{long['id']}/actions/approve", {})
    if long2:
        call("carol", "POST", f"/labs/bench-bookings/{long2['id']}/actions/reject", {"reason": "The bench is needed for the release test that day. Please book the week after."})  # fmt: skip
    call("alice", "POST", "/labs/bench-slot-watches", {"bench_id": benches["HIL Bench 1"], "starts_at": at(1, 12), "ends_at": at(1, 18)})  # fmt: skip
    call("carol", "POST", f"/labs/benches/{benches['HIL Bench 1']}/actions/favorite", {"is_favorite": True})

if want("keys"):
    locker = call("carol", "POST", "/labs/key-lockers", {"name": "Main key locker", "location": "Next to the lab entrance", "room_id": rooms["Embedded Systems Lab"], "slot_count": 8})  # fmt: skip
    board = call("carol", "GET", f"/labs/key-lockers/{locker['id']}")
    keys = []
    for slot, (code, name, cat) in zip(board["slots"], (("K-01", "HIL Test Room", "Room"), ("K-02", "Embedded Systems Lab", "Room"), ("K-03", "Dry cabinet", "Cabinet"), ("K-04", "Server rack", "Rack"), ("K-05", "Mobile HIL cart", "Vehicle bay"), ("K-06", "Storage cabinet", "Cabinet")), strict=False):  # fmt: skip
        keys.append(call("carol", "POST", "/labs/lab-keys", {"slot_id": slot["id"], "code": code, "name": name, "category": cat}))
    call("carol", "POST", "/labs/key-loans", {"key_id": keys[1]["id"], "holder_id": ID["alice"], "due_at": at(0, 17)})
    call("olivia", "POST", "/labs/key-bookings", {"key_id": keys[0]["id"], "starts_at": at(0, 14), "ends_at": at(0, 18)})
    call("carol", "POST", "/labs/key-bookings", {"key_id": keys[3]["id"], "starts_at": at(0, 13), "ends_at": at(0, 15)})
    call("eddie", "POST", "/labs/key-bookings", {"key_id": keys[2]["id"], "starts_at": at(1, 9), "ends_at": at(1, 12)})

if want("equipment"):
    psu = equipment["DP831 DC power supply"]
    call("carol", "POST", "/labs/downtimes", {"resource_type": "bench", "resource_id": benches["ESD assembly table"], "condition": "in_maintenance", "reason": "calibration", "starts_at": (NOW + timedelta(minutes=1)).isoformat(), "ends_at": at(1, 17), "notes": "ESD mat replacement and measurement", "booking_access": "closed"})  # fmt: skip
    call("carol", "POST", "/labs/downtimes", {"resource_type": "bench", "resource_id": benches["HIL Bench 2"], "condition": "in_maintenance", "reason": "maintenance", "starts_at": at(4, 8), "ends_at": at(4, 17), "notes": "Fan filter change", "booking_access": "lab_operators"})  # fmt: skip
    spare = [e for name in ("Handheld multimeter", "J-Link PRO debugger", "VN1630A CAN/LIN interface", "Single-board computer") for e in equipment.get(name, [])]  # fmt: skip
    service = [e for group in equipment.values() for e in group if e.get("category", {}).get("name") == "Instrument"]
    for i, e in enumerate(service):
        if i == 2:
            continue
        done, due = (-400 + i * 6, -35 + i * 6) if i < 2 else (-340 + i * 30, 25 + i * 30)
        call("carol", "POST", "/labs/service-records", {"resource_type": "equipment", "resource_id": e["id"], "kind": "calibration", "performed_at": at(done, 10), "result": "pass", "next_due_at": at(due, 10), "vendor": "Example Calibration GmbH", "certificate_no": f"CAL-26-{410 + i}"})  # fmt: skip
    call("carol", "POST", "/labs/service-records", {"resource_type": "room", "resource_id": rooms["HIL Test Room"], "kind": "safety_test", "performed_at": at(-20, 9), "result": "pass", "next_due_at": at(345, 9), "vendor": "Example Safety Services", "notes": "Yearly electrical safety test"})  # fmt: skip
    lent = 0
    for e in spare:
        if lent < 2 and call("carol", "POST", f"/labs/equipment/{e['id']}/actions/hand-over", {"borrower_id": ID["dave" if lent else "eddie"], "purpose": "Vehicle test", "due_at": at(3 + lent * 4, 17), "condition_out": "Good, with cable"}, quiet=True):  # fmt: skip
            lent += 1
    print("lent", lent, "calibrated", len(service), len(psu))

if want("licenses"):
    ref = {k: {r["name"]: r["id"] for r in rows("carol", f"/labs/licenses/reference-data/{k}")} for k in ("products", "vendors", "types", "categories")}  # fmt: skip
    for n, (prod, vendor, kind, seats, due) in enumerate((("CANoe", "Vector", "Annual subscription", 5, 210), ("CANoe", "Vector", "Annual subscription", 1, 18), ("CANape", "Vector", "Perpetual", 2, None), ("TRACE32 PowerView", "Lauterbach", "Annual subscription", 3, 96), ("MATLAB", "MathWorks", "Annual subscription", 10, -6)), 1):  # fmt: skip
        body = {"sku": f"LIC-{n:03d}", "name": f"{prod} {['', 'floating', 'node-locked', 'measurement', 'debug', 'campus'][n]}", "product_id": ref["products"][prod], "vendor_id": ref["vendors"][vendor], "type_id": ref["types"][kind], "category_id": ref["categories"]["Test software"], "seats": seats, "owner_id": ID["carol"]}  # fmt: skip
        if due is not None:
            body["expires_at"] = at(due, 12)
        lic = call("carol", "POST", "/labs/licenses", body)
        if lic and n in (1, 2, 4):
            pc = next(e for name, g in equipment.items() if name.startswith("PC-HIL-01") for e in g)
            call("carol", "POST", f"/labs/licenses/{lic['id']}/actions/assign", {"equipment_id": pc["id"]})
    for p in rows("adam", "/labs/license-checks/presets")[:1]:
        call("adam", "POST", "/labs/license-checks", {"preset_key": p["key"], "is_lab_wide": True})

if want("tickets"):
    cats = {c["name"]: c["id"] for c in rows("carol", "/service-desk/categories/options")}
    prio = {c["name"]: c["id"] for c in rows("carol", "/service-desk/priorities/options")}
    status = {c["name"]: c["id"] for c in rows("carol", "/service-desk/statuses/options")}
    labels = {c["name"]: c["id"] for c in rows("carol", "/service-desk/labels/options?q=hardware")}

    def ticket(who, subject, text, cat, p, kind="incident", **extra):
        return call(who, "POST", "/service-desk/tickets", {"subject": subject, "description": text, "category_id": cats[cat], "priority_id": prio[p], "ticket_type": kind, **extra})  # fmt: skip

    link = lambda name: [{"resource_type": "bench", "resource_id": str(benches[name])}]  # noqa: E731
    t = [
        ticket("alice", "HIL Bench 1: CAN interface not found after reboot", "CANoe does not find the VN1640A since this morning. I restarted the PC twice. The LED on the interface is red.", "Bench problem", "High", linked_resources=link("HIL Bench 1")),
        ticket("alice", "Need CANape on PC-HIL-02", "I need CANape for measurements on the parking assist project next week.", "Software and licenses", "Medium", "service_request"),
        ticket("dave", "Oscilloscope probe is broken", "The second probe on Workbench A has a loose tip.", "Equipment problem", "Low", linked_resources=link("Workbench A")),
        ticket("eddie", "No network on Workbench B", "The switch port seems to be down.", "Bench problem", "Critical", linked_resources=link("Workbench B")),
        ticket("alice", "Access to the HIL Test Room", "Please add me to the access list of the room.", "Access", "Low", "service_request"),
    ]  # fmt: skip

    def version(k):
        return call("carol", "GET", f"/service-desk/tickets/{k}")["version"]

    def move(k, to, **extra):
        call("carol", "POST", f"/service-desk/tickets/{k}/actions/transition", {"to_status_id": status[to], "version": version(k), **extra})  # fmt: skip

    if all(t):
        k = [x["key"] for x in t]
        call("carol", "POST", f"/service-desk/tickets/{k[0]}/actions/assign", {"assignee_id": ID["carol"], "version": version(k[0])})
        move(k[0], "In Progress")
        call("carol", "PATCH", f"/service-desk/tickets/{k[0]}", {"label_ids": [labels["hardware"]], "version": version(k[0])})
        call("carol", "POST", f"/service-desk/tickets/{k[0]}/comments", {"body": "Thanks, Alice. I am at the bench now and will swap the USB cable first.", "visibility": "public"})  # fmt: skip
        call("carol", "POST", f"/service-desk/tickets/{k[0]}/comments", {"body": "Spare VN1640A is in the tool drawer cabinet if the cable is not the cause.", "visibility": "internal"})  # fmt: skip
        call("alice", "POST", f"/service-desk/tickets/{k[0]}/comments", {"body": "Great, thank you. My booking starts at 13:00.", "visibility": "public"})  # fmt: skip
        call("carol", "POST", f"/service-desk/tickets/{k[0]}/work-logs", {"time_spent_minutes": 25, "description": "Checked cable and driver"})  # fmt: skip
        call("carol", "POST", f"/service-desk/tickets/{k[1]}/actions/assign", {"assignee_id": ID["olivia"], "version": version(k[1])})
        call("carol", "POST", f"/service-desk/tickets/{k[1]}/comments", {"body": "Which project should the license be booked on?", "visibility": "public"})  # fmt: skip
        move(k[1], "Waiting for Customer", reason="Waiting for the project")
        call("carol", "POST", f"/service-desk/tickets/{k[3]}/actions/assign", {"assignee_id": ID["eddie"], "version": version(k[3])})
        move(k[4], "Resolved", resolution_summary="Added to the access list.", resolution_code="fulfilled")
        call("carol", "POST", f"/service-desk/tickets/{k[4]}/work-logs", {"time_spent_minutes": 10, "description": "Access list updated"})

if want("requisitions"):
    pr = {p["name"]: p["id"] for p in rows("olivia", "/labs/requisition-priorities")}

    def req(who, lines, needed, notes, supplier=""):
        return call(who, "POST", "/labs/requisitions", {"supplier": supplier, "request_date": day(-12), "needed_by_date": day(needed), "sourcing_channel": "company_procurement", "notes": notes, "items": [{"description": d, "quantity": q, "unit_price": EUR(c), "purpose": why, "priority_id": pr[p], "unit": "pcs"} for d, q, c, why, p in lines]})  # fmt: skip

    def paper(who, r, kind, name):
        d = call(who, "POST", f"/labs/requisitions/{r}/documents", {"document_type": kind, "reference_number": name, "document_date": day(-5)}, files=(f"{name}.pdf", "application/pdf", PDF + f"% {name} {kind}\n".encode()))  # fmt: skip
        return [d["id"]] if d else []

    def order(who, r, number):
        call(who, "POST", f"/labs/requisitions/{r}/actions/change-status", {"to_status": "submitted", "company_request_number": f"PR-{number}"})  # fmt: skip
        docs = paper(who, r, "purchase_order", f"PO-{number}")
        call(who, "POST", f"/labs/requisitions/{r}/actions/change-status", {"to_status": "ordered", "purchase_order_number": f"PO-{number}", "supplier": "Example Electronics GmbH", "document_ids": docs})  # fmt: skip

    draft = req("olivia", [("CAN FD interface, 4 channels", 2, 1850, "Second HIL bench", "High"), ("DB9 Y-cable, 2 m", 6, 14.5, "Bench wiring", "Normal"), ("Bench power supply, 3 channels", 1, 689, "Replace broken unit", "Normal")], 30, "Interfaces for HIL Bench 2")  # fmt: skip
    if draft:
        call("olivia", "PUT", f"/labs/requisitions/{draft['id']}/collaborators/{ID['eddie']}", {"role": "editor"})
    wait = req("olivia", [("Oscilloscope probe, 500 MHz", 4, 310, "Replace worn probes", "High"), ("ESD wrist strap", 10, 9.9, "Assembly table", "Low")], 21, "Workbench consumables")  # fmt: skip
    if wait:
        call("olivia", "POST", f"/labs/requisitions/{wait['id']}/actions/request-approval", {"approver_ids": [ID["paul"], ID["adam"]], "note": "Needed before the January release test."})  # fmt: skip
    one = req("olivia", [("Nucleo-144 board", 10, 28, "Bring-up kits", "Normal"), ("Debug probe", 3, 420, "Workbenches", "High")], 4, "Bring-up kits")  # fmt: skip
    two = req("eddie", [("Rack shelf 1U", 4, 62, "Server rack", "Normal"), ("Patch cable Cat 6A, 1 m", 40, 3.2, "Network rack", "Low")], -3, "Rack work")  # fmt: skip
    three = req("olivia", [("Label printer tape", 12, 11.5, "Equipment labels", "Low")], -6, "Labels")
    for r, who, n in ((one, "olivia", 48211), (two, "eddie", 48190), (three, "olivia", 48102)):
        if r:
            order(who, r["id"], n)

    def receive(who, r, accept):
        detail = call(who, "GET", f"/labs/requisitions/{r['id']}")
        items = detail.get("items") or rows(who, f"/labs/requisitions/{r['id']}/items")
        docs = paper(who, r["id"], "delivery_note", f"DN-{r['id']}77")
        call(who, "POST", f"/labs/requisitions/{r['id']}/receipts", {"received_at": at(-1, 10), "carrier": "Example Parcel", "delivery_note_number": f"DN-{r['id']}77", "lines": [{"item_id": i["id"], "quantity_accepted": a} for i, a in zip(items, accept, strict=False) if a], "document_ids": docs})  # fmt: skip

    if three and one:
        receive("sam", three, [12])
        receive("sam", one, [6, 0])

if want("expenses"):
    for name, kind, rk, rid, amount, period, start, supplier in (
        ("Lab space rent", "rent", "room", rooms["Embedded Systems Lab"], 4200, "monthly", -330, "Example Real Estate"),
        ("HIL room electricity", "utilities", "room", rooms["HIL Test Room"], 610, "monthly", -330, "City Energy"),
        ("Oscilloscope calibration", "calibration", "equipment", equipment["Mixed-signal oscilloscope"][0]["id"], 480, "one_time", -70, "Example Calibration GmbH"),
        ("HIL cabinet service contract", "service_contract", "station", stations["HIL test cabinet"], 1900, "quarterly", -300, "Example Test Systems"),
        ("Bench power supply repair", "repair", "equipment", equipment["Triple-output DC power supply"][0]["id"], 265, "one_time", -31, "Example Electronics GmbH"),
    ):  # fmt: skip
        e = call("fiona", "POST", "/labs/expenses", {"resource_kind": rk, "resource_id": rid, "name": name, "expense_type": kind, "supplier": supplier, "reference": f"INV-{abs(start)}{amount}", "cost": EUR(amount), "billing_period": period, "start_date": day(start)})  # fmt: skip
        step = {"monthly": 30, "quarterly": 90}.get(period)
        for d in range(start + 5, 0, step) if step and e else ([start + 10] if e else []):
            call("fiona", "POST", f"/labs/expenses/{e['id']}/payments", {"transaction_type": "payment", "total": EUR(amount), "paid_date": day(d), "reference": f"BANK-{1000 + abs(d)}"})  # fmt: skip

if want("five_s"):
    tpl = rows("carol", "/labs/five-s/templates")[0]["id"]

    def photo(i):
        """A neutral drawn picture, clearly a sample and different each time (the app refuses copies)."""
        image = Image.new("RGB", (1200, 900), (226, 229, 236))
        d = ImageDraw.Draw(image)
        d.rectangle((0, 620, 1200, 900), fill=(188, 194, 206))
        for n in range(5):
            x = 90 + n * 215 + i * 7 % 60
            d.rounded_rectangle((x, 420 - (n * 53 + i * 31) % 160, x + 160, 640), 14, fill=(120 + n * 18, 132 + n * 14, 158 + n * 9))
        d.text((40, 30), f"Sample photo {i + 1}", fill=(70, 76, 92), font_size=54)
        out = io.BytesIO()
        image.save(out, "JPEG", quality=88)
        return out.getvalue()

    def audit(who, kind, target, scores, fixes=(), submit=True, review=None):
        a = call(who, "POST", "/labs/five-s/audits", {"template_id": tpl, "entry_mode": "live", "target_type": kind, "target_id": target})  # fmt: skip
        if not a:
            return None
        base = f"/labs/five-s/audits/{a['id']}"
        call(who, "POST", base + "/actions/start", {}, quiet=True)
        answers = call(who, "GET", base).get("answers") or []
        for i, answer in enumerate(answers):
            if i < len(scores):
                call(who, "PUT", f"{base}/answers/{answer['id']}", {"score": scores[i], "is_not_applicable": False, "remark": "" if scores[i] > 3 else "See the fix"})  # fmt: skip
        for i, answer in enumerate(answers):
            if i < len(scores) and scores[i] < 4:
                call(who, "POST", base + "/photos", {"kind": "general", "answer_id": answer["id"]}, files=(f"IMG_{i:04d}.jpg", "image/jpeg", photo(i)))  # fmt: skip
        done = [call(who, "POST", base + "/fixes", {"answer_id": answers[i]["id"], "kind": kind_, "title": title, "owner_id": ID[owner], "due_date": day(due)}) for i, kind_, title, owner, due in fixes]  # fmt: skip
        if submit and not call(who, "POST", base + "/actions/submit", {"conducted_date": day(0)}, quiet=True):
            for i, detail in enumerate(json.loads(call.error)["error"]["details"]):  # checks that always need a photo
                body = {"kind": "general", "answer_id": detail["field"].split(".")[1]}
                call(who, "POST", base + "/photos", body, files=(f"IMG_{50 + i:04d}.jpg", "image/jpeg", photo(50 + i)))
            call(who, "POST", base + "/actions/submit", {"conducted_date": day(0)})
        if submit and review:
            call(review, "POST", base + "/actions/review", {"decision": "approve", "comment": "Agreed."})
        return done

    n = 20
    S5 = rooms["Embedded Systems Lab"], rooms["HIL Test Room"]
    audit("olivia", "bench", benches["Workbench A"], [5, 4, 3, 5, 4, 5, 5, 3, 4, 5, 4, 5, 5, 4, 5, 4, 5, 5, 4, 5], [(2, "red_tag", "Unlabelled power supply under the bench", "alice", 5), (7, "fix", "Label the CAN cables", "dave", 7)], review="carol")  # fmt: skip
    audit("olivia", "room", S5[1], [5] * 12 + [4] * 8, review="carol")
    audit("eddie", "station", stations["Storage cabinet"], [3, 2, 3, 3, 4, 3, 2, 4, 3, 4, 3, 3, 4, 4, 3, 3, 4, 3, 4, 3], [(1, "fix", "Clear the top shelf", "eddie", 3), (6, "fix", "Replace the torn floor marking", "olivia", 10)])  # fmt: skip
    audit("carol", "room", S5[0], [5, 4, 5, 4, 4, 5, 3], submit=False)
    for target, cad, start in ((S5[0], "monthly", 20), (S5[1], "every_2_months", 40)):
        call("adam", "POST", "/labs/five-s/schedules", {"target_type": "room", "target_id": target, "template_id": tpl, "cadence": cad, "start_date": day(start), "rotation_user_ids": [ID["carol"], ID["olivia"], ID["eddie"]]})  # fmt: skip

if want("audit"):
    s = call("carol", "POST", "/labs/audit-sessions", {"title": "December stocktake: Embedded Systems Lab", "scope_kind": "container", "root_room_id": rooms["Embedded Systems Lab"], "include_descendants": True})  # fmt: skip
    if s:
        sid = s.get("id") or s["session"]["id"]
        for i, item in enumerate(rows("carol", f"/labs/audit-sessions/{sid}/items?page_size=50")[:38]):
            uid = item.get("resource_uid") or item.get("uid") or item["resource"]["uid"]
            result = "FAIL" if i in (9, 23) else "PASS"
            call("carol", "POST", f"/labs/audit-sessions/{sid}/scans", {"resource_uid": uid, "result": result, "remarks": "Label is not readable" if result == "FAIL" else ""})  # fmt: skip

if want("telemetry"):
    pc = {n: g[0]["id"] for n, g in equipment.items() if n.startswith("PC-")}
    gw = call("carol", "POST", "/labs/telemetry/gateways", {"equipment_id": pc["PC-HIL-01"], "kind": "room_host"})
    call("carol", "POST", f"/labs/telemetry/gateways/{gw['id']}/actions/bind-scope", {"target_type": "room", "target_id": rooms["HIL Test Room"]})  # fmt: skip
    reg = lambda n, scale, kind="float32": {"function_code": 3, "register": n, "type": kind, "scale": scale, **({"words": 2} if kind == "float32" else {})}  # noqa: E731,E501  # fmt: skip
    meter = call("carol", "POST", "/labs/telemetry/device-profiles", {"key": "example_meter_1p", "protocol": "modbus", "manufacturer": "Example Instruments", "model": "Single-phase meter", "read_map": {"power_w": reg(0, 1)}, "notes": "Bench test: 3 loads compared with a reference meter, all within 1 %."})  # fmt: skip
    probe = call("carol", "POST", "/labs/telemetry/device-profiles", {"key": "example_climate_probe", "protocol": "modbus", "manufacturer": "Example Instruments", "model": "Climate probe", "read_map": {"temperature_c": reg(0, 0.1, "int16"), "humidity_percent": reg(1, 0.1, "uint16")}, "notes": "Bench test: compared with the room thermometer for one hour."})  # fmt: skip
    for p in (meter, probe):
        call("adam", "POST", f"/labs/telemetry/device-profiles/{p['id']}/actions/approve")
    call("carol", "POST", "/labs/telemetry/device-profiles", {"key": "example_meter_3p", "protocol": "modbus", "manufacturer": "Example Instruments", "model": "Three-phase meter", "read_map": {"power_w": reg(12, 1)}, "notes": "Bench test: total power compared with a clamp meter at 0.5, 1 and 2 kW. All within 1 %."})  # fmt: skip
    switches = [e["id"] for n in ("CAN gateway 1U", "Serial console server 1U", "Managed switch 1U") for e in equipment.get(n, [])]
    config = {"gateway": pc["PC-HIL-01"], "channels": []}
    for i, (station, unit, prof, metrics, label) in enumerate((("HIL station 1", 1, meter, ["power_w"], "Mains"), ("HIL station 2", 2, meter, ["power_w"], "Mains"), ("HIL station 1", 3, probe, ["temperature_c", "humidity_percent"], "Climate"))):  # fmt: skip
        src = call("carol", "POST", "/labs/telemetry/sources", {"kind": "modbus_tcp", "device_uid": f"02:00:00:00:00:{10 + i}", "manufacturer": "Example Instruments", "model": "Serial gateway", "equipment_id": switches[i], "install_location_type": "station", "install_location_id": stations[station], "modbus": {"network_host": f"192.168.50.{21 + i}"}})  # fmt: skip
        target = ("room", rooms["HIL Test Room"]) if label == "Climate" else ("station", stations[station])
        ch = src and call("carol", "POST", f"/labs/telemetry/sources/{src['id']}/channels", {"unit_id": unit, "profile_id": prof["id"], "metrics": metrics, "label": label, "target_type": target[0], "target_id": target[1]})  # fmt: skip
        for c in ch if isinstance(ch, list) else (ch or {}).get("items", (ch or {}).get("channels", [])):
            config["channels"].append([src["device_uid"], c["id"], (c["metric"].get("key") or c["metric"]["id"]) if isinstance(c["metric"], dict) else c["metric"]])
    for metric, warn, crit in (("temperature_c", 28, 32), ("humidity_percent", 60, 70)):
        call("carol", "POST", "/labs/telemetry/thresholds", {"metric_id": metric, "warning_high": str(warn), "critical_high": str(crit)})
    call("carol", "POST", "/labs/telemetry/thresholds", {"metric_id": "power_w", "warning_high": "900", "critical_high": "1400", "target_type": "station", "target_id": stations["HIL station 1"]})  # fmt: skip
    json.dump(config, open("telemetry_channels.json", "w"))
    print(config)

print("done, failed calls:", failed)
