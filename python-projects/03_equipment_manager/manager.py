"""Local biomedical equipment management demo using Python and SQLite."""
import argparse
import csv
import html
import io
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

DEFAULT_DB = Path(__file__).with_name("equipment.db")
DEPARTMENTS = ("Cardiology", "Emergency", "ICU", "Imaging", "Med-Surg", "Outpatient")
PRIORITIES = ("Routine", "Elevated", "High")
WORK_TYPES = ("Preventive", "Corrective", "Inspection")
SCHEMA = """
CREATE TABLE IF NOT EXISTS assets (
    asset_id TEXT PRIMARY KEY, device TEXT NOT NULL, department TEXT NOT NULL,
    last_service TEXT NOT NULL, interval_days INTEGER NOT NULL CHECK(interval_days BETWEEN 1 AND 3650)
);
CREATE TABLE IF NOT EXISTS work_orders (
    id INTEGER PRIMARY KEY, asset_id TEXT NOT NULL REFERENCES assets(asset_id),
    work_type TEXT NOT NULL, priority TEXT NOT NULL, description TEXT NOT NULL,
    opened TEXT NOT NULL, closed TEXT,
    CHECK(work_type IN ('Preventive','Corrective','Inspection')),
    CHECK(priority IN ('Routine','Elevated','High'))
);
"""


@contextmanager
def connect(db_path):
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize(db_path, seed=True, today=None):
    today = today or date.today()
    with connect(db_path) as db:
        db.executescript(SCHEMA)
        if seed and not db.execute("SELECT 1 FROM assets LIMIT 1").fetchone():
            examples = [
                ("BM-101", "Infusion pump", "Med-Surg", 195, 180),
                ("BM-102", "Patient monitor", "ICU", 165, 180),
                ("BM-103", "ECG recorder", "Cardiology", 42, 90),
                ("BM-104", "Portable suction unit", "Emergency", 70, 90),
                ("BM-105", "Ultrasound unit", "Imaging", 365, 365),
                ("BM-106", "Exam light", "Outpatient", 12, 90),
            ]
            db.executemany("INSERT INTO assets VALUES (?, ?, ?, ?, ?)", [
                (asset, device, dept, (today - timedelta(days=age)).isoformat(), interval)
                for asset, device, dept, age, interval in examples
            ])
            db.executemany(
                "INSERT INTO work_orders(asset_id, work_type, priority, description, opened, closed) VALUES (?,?,?,?,?,?)",
                [
                    ("BM-101", "Preventive", "High", "Review scheduled maintenance records.", (today-timedelta(days=5)).isoformat(), None),
                    ("BM-102", "Corrective", "Elevated", "Investigate reported display issue in training scenario.", (today-timedelta(days=2)).isoformat(), None),
                    ("BM-103", "Inspection", "Routine", "Document equipment inventory label.", (today-timedelta(days=10)).isoformat(), (today-timedelta(days=8)).isoformat()),
                ],
            )


def clean(value, label, max_length):
    value = value.strip()
    if not value or len(value) > max_length:
        raise ValueError(f"{label} must contain 1–{max_length} characters.")
    return value


def add_asset(db_path, asset_id, device, department, last_service, interval_days, today=None):
    today = today or date.today()
    asset_id = clean(asset_id, "Asset ID", 24)
    device = clean(device, "Device name", 80)
    if department not in DEPARTMENTS:
        raise ValueError("Choose a valid department.")
    service = date.fromisoformat(last_service)
    interval = int(interval_days)
    if service > today or not 1 <= interval <= 3650:
        raise ValueError("Service must not be in the future; interval must be 1–3650 days.")
    with connect(db_path) as db:
        db.execute("INSERT INTO assets VALUES (?, ?, ?, ?, ?)", (asset_id, device, department, service.isoformat(), interval))


def open_order(db_path, asset_id, work_type, priority, description, today=None):
    today = today or date.today()
    if work_type not in WORK_TYPES or priority not in PRIORITIES:
        raise ValueError("Invalid work type or priority.")
    description = clean(description, "Description", 500)
    with connect(db_path) as db:
        cursor = db.execute(
            "INSERT INTO work_orders(asset_id, work_type, priority, description, opened) VALUES (?, ?, ?, ?, ?)",
            (asset_id, work_type, priority, description, today.isoformat()),
        )
        return cursor.lastrowid


def close_order(db_path, order_id, today=None):
    today = today or date.today()
    with connect(db_path) as db:
        order = db.execute("SELECT * FROM work_orders WHERE id = ?", (order_id,)).fetchone()
        if not order or order["closed"] is not None:
            raise ValueError("Work order does not exist or is already closed.")
        if date.fromisoformat(order["opened"]) > today:
            raise ValueError("Closure date cannot precede the opening date.")
        db.execute("UPDATE work_orders SET closed=? WHERE id=?", (today.isoformat(), order_id))
        # Preventive work updates the planning record in the same transaction.
        if order["work_type"] == "Preventive":
            db.execute("UPDATE assets SET last_service=MAX(last_service, ?) WHERE asset_id=?", (today.isoformat(), order["asset_id"]))


def inventory(db_path, today=None):
    today = today or date.today()
    with connect(db_path) as db:
        rows = db.execute("SELECT * FROM assets").fetchall()
    results = []
    for row in rows:
        item = dict(row)
        due = date.fromisoformat(item["last_service"]) + timedelta(days=item["interval_days"])
        days = (due - today).days
        item.update(next_due=due.isoformat(), days_remaining=days,
                    status="Overdue" if days < 0 else "Due soon" if days <= 30 else "Scheduled")
        results.append(item)
    return sorted(results, key=lambda item: (item["days_remaining"], item["asset_id"]))


def work_orders(db_path):
    with connect(db_path) as db:
        return [dict(row) for row in db.execute("""
            SELECT w.*, a.device FROM work_orders w JOIN assets a ON a.asset_id=w.asset_id
            ORDER BY w.closed IS NOT NULL,
            CASE priority WHEN 'High' THEN 0 WHEN 'Elevated' THEN 1 ELSE 2 END, w.id DESC
        """)]


def summarize(assets, orders):
    return {
        "Assets": len(assets),
        "Overdue PM": sum(a["status"] == "Overdue" for a in assets),
        "Due in 30 days": sum(a["status"] == "Due soon" for a in assets),
        "Open orders": sum(o["closed"] is None for o in orders),
    }


def csv_export(assets):
    output = io.StringIO()
    fields = ["asset_id", "device", "department", "last_service", "interval_days", "next_due", "days_remaining", "status"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for asset in assets:
        # Guard spreadsheet applications against formula-like user input.
        writer.writerow({key: "'" + val if isinstance(val, str) and val.startswith(("=", "+", "-", "@", "\t", "\r")) else val for key, val in asset.items()})
    return output.getvalue().encode("utf-8")


def e(value):
    return html.escape(str(value), quote=True)


def options(values):
    return "".join(f'<option value="{e(value)}">{e(value)}</option>' for value in values)


def page(db_path, token, query="", message="", today=None):
    today = today or date.today()
    assets = inventory(db_path, today)
    orders = work_orders(db_path)
    summary = summarize(assets, orders)
    shown_assets = [a for a in assets if query.casefold() in " ".join(str(v) for v in a.values()).casefold()]
    hidden = f'<input type="hidden" name="token" value="{e(token)}">'
    cards = "".join(f'<div class="stat"><small>{e(label)}</small><strong>{value}</strong></div>' for label, value in summary.items())
    asset_rows = "".join(
        f'<tr><td><b>{e(a["asset_id"])}</b><small>{e(a["device"])}</small></td><td>{e(a["department"])}</td>'
        f'<td>{e(a["next_due"])}</td><td>{a["days_remaining"]}</td>'
        f'<td><span class="status {a["status"].lower().replace(" ", "-")}">{e(a["status"])}</span></td></tr>'
        for a in shown_assets
    ) or '<tr><td colspan="5">No matching assets.</td></tr>'
    order_rows = []
    for o in orders:
        action = (f'<form method="post" action="/close">{hidden}<input type="hidden" name="id" value="{o["id"]}"><button class="secondary">Close</button></form>'
                  if o["closed"] is None else e(o["closed"]))
        order_rows.append(f'<tr><td><b>WO-{o["id"]:03}</b><small>{e(o["asset_id"])} · {e(o["device"])}</small></td>'
                          f'<td>{e(o["work_type"])}<small>{e(o["description"])}</small></td>'
                          f'<td>{e(o["priority"])}</td><td>{"Open" if o["closed"] is None else "Closed"}</td><td>{action}</td></tr>')
    order_options = "".join(f'<option value="{e(a["asset_id"])}">{e(a["asset_id"])} — {e(a["device"])}</option>' for a in assets)
    bars = []
    for dept in DEPARTMENTS:
        count = sum(a["department"] == dept for a in assets)
        if count:
            bars.append(f'<div class="bar-row"><span>{e(dept)}</span><div class="track"><div class="fill" style="width:{100*count/max(1,len(assets)):.1f}%"></div></div><b>{count}</b></div>')
    notice = f'<p class="notice" role="status">{e(message)}</p>' if message else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Clinical Engineering Desk</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f2f5f9;color:#172b3c;font:15px system-ui,sans-serif}}header{{background:#142c40;color:white;padding:30px max(24px,calc((100% - 1150px)/2));border-bottom:5px solid #2baf9b}}h1{{margin:0;font-size:29px}}header p{{color:#bbd3df;margin:7px 0 0}}main{{max-width:1198px;margin:auto;padding:24px}}h2{{font-size:19px;margin:0 0 16px}}small{{display:block;color:#50677a;font-size:12px;margin-top:4px}}.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:20px}}.stat,.panel{{background:white;border:1px solid #dce5ec;border-radius:12px;padding:20px;box-shadow:0 2px 7px #2445610a}}.stat strong{{font-size:32px;display:block;margin-top:7px;color:#153c52}}.stat small{{font-weight:600}}.layout{{display:grid;grid-template-columns:2fr 1fr;gap:18px;align-items:start}}.panel{{min-width:0;margin-bottom:18px}}.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{padding:11px 8px;text-align:left;border-bottom:1px solid #e9eef2;vertical-align:top}}th{{color:#52687b;font-size:11px;text-transform:uppercase;letter-spacing:.03em}}.status{{display:inline-block;border-radius:20px;padding:4px 8px;font-size:11px;font-weight:650;white-space:nowrap}}.overdue{{background:#fee2e2;color:#9c2222}}.due-soon{{background:#fef0d1;color:#885600}}.scheduled{{background:#d8f4ec;color:#126653}}label{{display:block;font-size:12px;font-weight:650;margin:12px 0 4px}}input,select,textarea{{width:100%;font:inherit;font-size:13px;padding:9px;border:1px solid #c8d7e2;border-radius:7px;background:#fff;color:#172b3c}}textarea{{min-height:74px;resize:vertical}}button,.button{{display:inline-block;background:#166a70;color:#fff;border:0;border-radius:7px;padding:9px 12px;font:600 13px system-ui;text-decoration:none;cursor:pointer}}button:hover,.button:hover{{background:#12555b}}.secondary{{background:#e7f0f2;color:#155460}}.form-button{{margin-top:14px;width:100%}}.toolbar{{display:flex;gap:8px;margin-bottom:12px}}.toolbar input{{flex:1;min-width:90px}}.bar-row{{display:grid;grid-template-columns:95px 1fr 20px;align-items:center;gap:10px;font-size:13px;margin:11px 0}}.track{{background:#e5edf1;border-radius:5px;height:9px}}.fill{{background:#299e92;height:9px;border-radius:5px}}.notice{{background:#deefee;border-left:3px solid #166a70;padding:12px;border-radius:5px}}footer{{font-size:12px;color:#536e7c;padding:0 0 12px}}@media(max-width:800px){{.layout{{grid-template-columns:1fr}}.stats{{grid-template-columns:repeat(2,1fr)}}main{{padding:14px}}.panel{{padding:14px}}}}
</style></head><body><header><h1>Clinical Engineering Desk</h1><p>Biomedical equipment inventory and maintenance planning · Training data · {today.isoformat()}</p></header>
<main>{notice}<div class="stats">{cards}</div><div class="layout"><div>
<section class="panel"><h2>Equipment inventory</h2><form class="toolbar" method="get" action="/"><input aria-label="Search inventory" name="q" value="{e(query)}" placeholder="Search asset, device or department"><button>Search</button><a class="button secondary" href="/export">Export CSV</a></form>
<div class="scroll"><table><thead><tr><th>Asset / equipment</th><th>Department</th><th>PM due</th><th>Days</th><th>Planning status</th></tr></thead><tbody>{asset_rows}</tbody></table></div></section>
<section class="panel"><h2>Work orders</h2><div class="scroll"><table><thead><tr><th>Order / asset</th><th>Task</th><th>Priority</th><th>Status</th><th>Close / date</th></tr></thead><tbody>{"".join(order_rows) or '<tr><td colspan="5">No work orders.</td></tr>'}</tbody></table></div></section>
<section class="panel"><h2>Assets by department</h2>{"".join(bars) or "<p>No assets yet.</p>"}</section></div><div>
<section class="panel"><h2>Register equipment</h2><form method="post" action="/asset">{hidden}
<label for="aid">Asset ID</label><input id="aid" name="asset_id" maxlength="24" required placeholder="BM-107">
<label for="device">Device name</label><input id="device" name="device" maxlength="80" required>
<label for="dept">Department</label><select id="dept" name="department">{options(DEPARTMENTS)}</select>
<label for="service">Last preventive service</label><input id="service" name="last_service" type="date" max="{today.isoformat()}" required value="{today.isoformat()}">
<label for="interval">Training service interval (days)</label><input id="interval" name="interval_days" type="number" min="1" max="3650" value="180" required>
<button class="form-button">Add equipment</button></form></section>
<section class="panel"><h2>Create work order</h2><form method="post" action="/order">{hidden}
<label for="asset">Equipment</label><select id="asset" name="asset_id" required>{order_options}</select>
<label for="work">Work type</label><select id="work" name="work_type">{options(WORK_TYPES)}</select>
<label for="priority">Priority</label><select id="priority" name="priority">{options(PRIORITIES)}</select>
<label for="desc">Description (no patient information)</label><textarea id="desc" name="description" maxlength="500" required></textarea><button class="form-button" {"disabled" if not assets else ""}>Create order</button></form></section></div></div>
<footer>Educational prototype. Maintenance status is a scheduling indicator only; it does not certify equipment for clinical use. Use fictional records only.</footer></main></body></html>"""


def handler_for(db_path, token, port):
    class Handler(BaseHTTPRequestHandler):
        def send_content(self, body, content_type, status=200, headers=None):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            for key, value in (headers or {}).items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def allowed_host(self):
            return self.headers.get("Host") in {f"127.0.0.1:{port}", f"localhost:{port}"}

        def do_GET(self):
            if not self.allowed_host():
                self.send_error(403)
                return
            url = urlsplit(self.path)
            if url.path == "/":
                params = parse_qs(url.query)
                body = page(db_path, token, params.get("q", [""])[0][:100], params.get("message", [""])[0][:200])
                self.send_content(body.encode(), "text/html; charset=utf-8")
            elif url.path == "/export":
                self.send_content(csv_export(inventory(db_path)), "text/csv; charset=utf-8", headers={"Content-Disposition": 'attachment; filename="equipment_export.csv"'})
            else:
                self.send_error(404)

        def do_POST(self):
            if not self.allowed_host():
                self.send_error(403)
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 8192:
                    self.send_error(400)
                    return
                data = parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True)
                fields = {key: values[0] for key, values in data.items()}
                if not secrets.compare_digest(fields.pop("token", "").encode(), token.encode()):
                    self.send_error(403, "Invalid form token")
                    return
                path = urlsplit(self.path).path
                if path == "/asset":
                    add_asset(db_path, **fields)
                    message = "Equipment registered."
                elif path == "/order":
                    open_order(db_path, **fields)
                    message = "Work order created."
                elif path == "/close":
                    close_order(db_path, int(fields["id"]))
                    message = "Work order closed."
                else:
                    self.send_error(404)
                    return
                self.send_response(303)
                self.send_header("Location", "/?" + urlencode({"message": message}))
                self.end_headers()
            except (ValueError, TypeError, KeyError, sqlite3.IntegrityError, UnicodeError) as error:
                body = page(db_path, token, message=f"Could not save: {error}")
                self.send_content(body.encode(), "text/html; charset=utf-8", 400)

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--empty", action="store_true", help="Do not insert fictional sample records")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Port must be 1–65535.")
    initialize(args.db, seed=not args.empty)
    server = HTTPServer(("127.0.0.1", args.port), handler_for(args.db, secrets.token_urlsafe(24), args.port))
    print(f"Open http://127.0.0.1:{args.port} in your browser. Press Ctrl+C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
