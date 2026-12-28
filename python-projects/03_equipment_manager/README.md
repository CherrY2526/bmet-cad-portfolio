# Biomedical Equipment Management System

[Read the one-page project report](03_Equipment_Management_System_Report.pdf).

Clinical Engineering Desk is a standalone local web application using Python's standard library and SQLite.

## Run

```bash
python3 manager.py
```

Open http://127.0.0.1:8000 in your browser. Six fictional assets and three fictional work orders are created on the first run. Press Ctrl+C in Terminal to stop the server.

If port 8000 is busy, run `python3 manager.py --port 8001` and open http://127.0.0.1:8001.

## Demo workflow

1. View planning metrics and equipment by department.
2. Search for an asset by ID, device, or department.
3. Register another fictional asset.
4. Create a simulated preventive or corrective work order.
5. Close a simulated preventive work order to update its planning date automatically. Closing corrective or inspection orders does not reset the preventive schedule.
6. Export the current equipment inventory to CSV.

The database file `equipment.db` is created beside the script and persists between sessions. To create another demo dataset without affecting the original, run `python3 manager.py --db another_demo.db`. Start with no sample records using `python3 manager.py --db empty_demo.db --empty`.

## Test

```bash
python3 -m unittest -v
```

## Design and limitations

The application binds to the local computer only, not a public network. SQLite transactions and foreign keys preserve records. HTML escaping and a per-session form token protect basic local form handling. It has no login, roles, audit-grade tracking, clinical risk assessment, or multiuser deployment support. Use fictional equipment only; closing an order is an administrative demonstration, not medical equipment clearance.
