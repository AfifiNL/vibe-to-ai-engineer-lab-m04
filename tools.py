"""The tools the assistant may ask for. The model only ever asks; this code decides and acts.

lookup_order   reads data/orders.csv and returns the order's status, item, date and tracking number (never the
               customer's name or email)
"""
import csv
from pathlib import Path

ORDERS = Path(__file__).parent / "data" / "orders.csv"


def lookup_order(order_id):
    for row in csv.DictReader(ORDERS.open()):
        if row["order_id"] == str(order_id).strip().upper():
            return {"found": True, "order_id": row["order_id"], "status": row["status"], "item": row["item"],
                    "placed": row["placed"], "tracking": row["tracking"] or None}
    return {"found": False, "order_id": order_id}


TOOLS = {"lookup_order": lookup_order}          # the allow-list: anything else the model asks for is refused
