"""Execute the published beginner project answers against independent Python checks."""
from collections import Counter
from contextlib import closing
from pathlib import Path
import re

import pytest

from academy.data import build


DOCUMENT = Path(__file__).with_name("BEGINNER-WALKTHROUGHS.md")
BLOCKS = re.findall(
    r"<!-- query:([A-Za-z0-9-]+) -->\s*" + "\x60\x60\x60sql\n" +
    r"(.*?)\n" + "\x60\x60\x60", DOCUMENT.read_text(encoding="utf-8"), re.DOTALL
)
QUERIES = dict(BLOCKS)


def table(db, name):
    # Only fixed training table names supplied by this test module.
    cursor = db.execute(f"SELECT * FROM {name}")
    keys = [col[0] for col in cursor.description]
    return [dict(zip(keys, row)) for row in cursor]


def expected_results(db):
    products = table(db, "products")
    categories = table(db, "categories")
    stores = table(db, "stores")
    inventory = table(db, "inventory")
    customers = table(db, "customers")
    regions = {r["region_id"]: r["name"] for r in table(db, "regions")}
    tickets = table(db, "support_tickets")
    suppliers = table(db, "suppliers")
    purchase_orders = table(db, "purchase_orders")
    sessions = table(db, "web_sessions")
    events = table(db, "web_events")

    active = [p for p in products if p["active"] == 1]
    low = min((p["list_price_cents"] for p in active), default=None)
    high = max((p["list_price_cents"] for p in active), default=None)
    counts = Counter(p["category_id"] for p in products)
    stock = Counter()
    for i in inventory:
        stock[i["store_id"]] += i["stock"]
    segment_region = Counter(
        (c["segment"], regions.get(c["region_id"], "Unknown"))
        for c in customers
    )
    years = Counter(c["joined_on"][:4] for c in customers)
    months = Counter(c["joined_on"][:7] for c in customers)
    known = sum(c["region_id"] is not None for c in customers)
    demand = Counter((t["topic"], t["priority"]) for t in tickets)
    closed = [t for t in tickets if t["closed_on"] is not None]
    ratings = [t["satisfaction"] for t in closed if t["satisfaction"] is not None]
    opened = [p for p in purchase_orders if p["status"] == "Open"]
    status = Counter((p["supplier_id"], p["status"]) for p in purchase_orders)
    late = [
        p for p in purchase_orders
        if p["status"] == "Received" and p["received_on"] is not None
        and p["received_on"] > p["expected_on"]
    ]
    late_count = Counter(p["supplier_id"] for p in late)
    identified = sum(s["customer_id"] is not None for s in sessions)

    return {
        "B-P1-active": [
            (p["product_id"], p["name"], p["list_price_cents"])
            for p in sorted(active, key=lambda p: (-p["list_price_cents"], p["product_id"]))
        ],
        "B-P1-extremes": sorted(
            [(p["product_id"], p["name"], p["list_price_cents"],
              int(p["list_price_cents"] == low), int(p["list_price_cents"] == high))
             for p in active if p["list_price_cents"] in (low, high)],
            key=lambda r: (r[2], r[0]),
        ),
        "B-P1-category": [
            (c["category_id"], c["name"], counts[c["category_id"]])
            for c in sorted(categories, key=lambda c: c["category_id"])
        ],
        "B-P1-stock": [
            (s["store_id"], s["name"], stock[s["store_id"]])
            for s in sorted(stores, key=lambda s: s["store_id"])
        ],
        "B-P1-low": sorted(
            (i["store_id"], i["product_id"], i["stock"], i["reorder_point"],
             "Out of stock" if i["stock"] == 0 else "Low stock")
            for i in inventory if i["stock"] == 0 or 0 < i["stock"] <= i["reorder_point"]
        ),
        "B-P2-segment-region": [(s, r, n) for (s, r), n in sorted(segment_region.items())],
        "B-P2-year": sorted(years.items()),
        "B-P2-month": sorted(months.items()),
        "B-P2-known": [(len(customers), known, len(customers) - known)],
        "B-P3-demand": [(t, p, n) for (t, p), n in sorted(demand.items())],
        "B-P3-status": [(len(tickets), len(tickets) - len(closed),
                         len(closed), len(closed) - len(ratings))],
        "B-P3-ratings": [(len(closed), len(ratings),
                          sum(ratings) / len(ratings) if ratings else None)],
        "B-P4-open": [
            (p["po_id"], p["supplier_id"], p["store_id"], p["ordered_on"], p["expected_on"])
            for p in sorted(opened, key=lambda p: (p["expected_on"], p["po_id"]))
        ],
        "B-P4-status": [
            (s["supplier_id"], s["name"], *(status[s["supplier_id"], k]
              for k in ("Received", "Open", "Cancelled")))
            for s in sorted(suppliers, key=lambda s: s["supplier_id"])
        ],
        "B-P4-late-detail": [
            (p["po_id"], p["supplier_id"], p["expected_on"], p["received_on"])
            for p in sorted(late, key=lambda p: (p["supplier_id"], p["po_id"]))
        ],
        "B-P4-late-count": [
            (s["supplier_id"], late_count[s["supplier_id"]])
            for s in sorted(suppliers, key=lambda s: s["supplier_id"])
        ],
        "B-P5-device": sorted(Counter(s["device"] for s in sessions).items()),
        "B-P5-source": sorted(Counter(s["source"] for s in sessions).items()),
        "B-P5-identity": [(len(sessions), identified, len(sessions) - identified)],
        "B-P5-events": sorted(Counter(e["event_type"] for e in events).items()),
    }


@pytest.fixture(scope="module", params=[(42, 1), (117, 2)], ids=["standard", "alternate"])
def dataset(request):
    seed, scale = request.param
    with closing(build(seed=seed, scale=scale)) as db:
        expected = expected_results(db)
        db.execute("PRAGMA query_only = ON")
        yield db, expected


def test_published_query_inventory():
    assert len(BLOCKS) == len(QUERIES) == 20
    assert Counter(key.split("-", 2)[0] + "-" + key.split("-", 2)[1]
                   for key in QUERIES) == {
        "B-P1": 5, "B-P2": 4, "B-P3": 3, "B-P4": 4, "B-P5": 4
    }
    with closing(build()) as db:
        assert QUERIES.keys() == expected_results(db).keys()


@pytest.mark.parametrize("query_id", sorted(QUERIES))
def test_published_answer(dataset, query_id):
    db, expected = dataset
    result = db.execute(QUERIES[query_id]).fetchall()
    assert result == expected[query_id]


def test_extremes_preserve_ties_and_single_price():
    with closing(build()) as db:
        db.execute("UPDATE products SET active = 0")
        db.execute("UPDATE products SET active = 1, list_price_cents = 100 WHERE product_id IN (1, 2)")
        rows = db.execute(QUERIES["B-P1-extremes"]).fetchall()
        assert [(r[0], r[3], r[4]) for r in rows] == [(1, 1, 1), (2, 1, 1)]
        db.execute("UPDATE products SET active = 0")
        assert db.execute(QUERIES["B-P1-extremes"]).fetchall() == []


def test_zero_and_reorder_boundary():
    with closing(build()) as db:
        db.executemany(
            "UPDATE inventory SET stock=?, reorder_point=? WHERE store_id=1 AND product_id=?",
            [(0, 0, 1), (5, 5, 2), (6, 5, 3)],
        )
        rows = {r[1]: r for r in db.execute(QUERIES["B-P1-low"]) if r[0] == 1}
        assert rows[1][-1] == "Out of stock"
        assert rows[2][-1] == "Low stock"
        assert 3 not in rows


def test_no_ratings_and_no_late_receipts():
    with closing(build()) as db:
        db.execute("UPDATE support_tickets SET satisfaction=NULL")
        closed, rated, average = db.execute(QUERIES["B-P3-ratings"]).fetchone()
        assert closed > 0 and rated == 0 and average is None
        db.execute("UPDATE purchase_orders SET received_on=expected_on WHERE status='Received'")
        assert db.execute(QUERIES["B-P4-late-detail"]).fetchall() == []
        assert all(count == 0 for _, count in db.execute(QUERIES["B-P4-late-count"]))
