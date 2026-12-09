"""Independently verify the intermediate project answers, not just their syntax."""
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
import re

import pytest

from academy.data import build
from academy.test_project_walkthroughs import table


BLOCKS = re.findall(
    r"<!-- query:([A-Za-z0-9-]+) -->\s*" + "\x60\x60\x60sql\n" +
    r"(.*?)\n" + "\x60\x60\x60",
    Path(__file__).with_name("INTERMEDIATE-WALKTHROUGHS.md").read_text(encoding="utf-8"),
    re.DOTALL,
)
QUERIES = dict(BLOCKS)


def index(db, name, key):
    return {r[key]: r for r in table(db, name)}


def rate(numerator, denominator):
    return 100.0 * numerator / denominator if denominator else None


def expected_results(db):
    customers = index(db, "customers", "customer_id")
    products = index(db, "products", "product_id")
    orders = index(db, "orders", "order_id")
    lines = index(db, "order_lines", "line_id")
    suppliers = index(db, "suppliers", "supplier_id")
    purchase_orders = index(db, "purchase_orders", "po_id")
    purchase_lines = table(db, "purchase_lines")
    offers = table(db, "supplier_products")
    campaigns = index(db, "campaigns", "campaign_id")
    contacts = table(db, "campaign_contacts")
    tickets = table(db, "support_tickets")
    shipments = table(db, "shipment_events")
    returns = table(db, "returns")
    inventory = table(db, "inventory")
    sessions = table(db, "web_sessions")
    payments = table(db, "payments")

    sales = {k: o for k, o in orders.items() if o["status"] == "Completed"}
    sold_products = set()
    order_units, order_revenue = Counter(), Counter()
    for l in lines.values():
        oid = l["order_id"]
        if oid in sales:
            sold_products.add(l["product_id"])
            order_units[oid] += l["quantity"]
            order_revenue[oid] += l["quantity"] * l["unit_price_cents"] * (100-l["discount_pct"]) // 100
    month_groups, channels = defaultdict(list), defaultdict(list)
    for oid, o in sales.items():
        month_groups[o["store_id"], o["ordered_on"][:7]].append(oid)
        channels[o["channel"]].append(oid)
    buyers = {o["customer_id"] for o in sales.values()}
    support = {t["customer_id"] for t in tickets}
    visitors = {s["customer_id"] for s in sessions if s["customer_id"] is not None}
    spend_groups = defaultdict(list)
    open_units = Counter()
    for l in purchase_lines:
        po = purchase_orders[l["po_id"]]
        if po["status"] == "Received":
            spend_groups[po["supplier_id"], products[l["product_id"]]["category_id"]].append(l)
        elif po["status"] == "Open":
            open_units[po["store_id"], l["product_id"]] += l["quantity"]
    min_offer = {}
    offer_keys = set()
    for x in offers:
        pid = x["product_id"]
        min_offer[pid] = min(min_offer.get(pid, x["wholesale_cents"]), x["wholesale_cents"])
        offer_keys.add((x["supplier_id"], pid))
    segments = Counter((name, customers[cid]["segment"])
                       for name, members in (("Buyers", buyers), ("Visitors", visitors))
                       for cid in members)
    contact_counts = Counter(c["campaign_id"] for c in contacts)
    respondents = Counter()
    for c in contacts:
        respondents[c["campaign_id"]] += c["responded"]
    channel_counts = defaultdict(lambda: [0, 0, 0])
    for cid, c in campaigns.items():
        x = channel_counts[c["channel"]]
        x[0] += c["budget_cents"]
        x[1] += contact_counts[cid]
        x[2] += respondents[cid]
    rates = {cid: rate(respondents[cid], n) for cid, n in contact_counts.items()}
    average = sum(rates.values())/len(rates) if rates else None

    dispatches = {s["order_id"]: s for s in shipments if s["event_type"] == "Dispatched"}
    deliveries = {s["order_id"]: s for s in shipments if s["event_type"] == "Delivered"}
    closed = [t for t in tickets if t["closed_on"] is not None]
    linked = [t for t in tickets if t["order_id"] is not None]
    order_customer = [o for o in orders.values() if o["customer_id"] in customers]
    return_lines = [r for r in returns if r["line_id"] in lines]
    return_orders = [r for r in return_lines if lines[r["line_id"]]["order_id"] in orders]
    settled = {p["order_id"] for p in payments if p["status"] == "Settled"}
    register = [
        ("customers.duplicate_key", len(customers), 0),
        ("orders.duplicate_key", len(orders), 0),
        ("returns.duplicate_key", len(returns), len(returns)-len({r["return_id"] for r in returns})),
        ("inventory.duplicate_key", len(inventory), len(inventory)-len({(i["store_id"],i["product_id"]) for i in inventory})),
        ("contacts.duplicate_key", len(contacts), len(contacts)-len({(c["campaign_id"],c["customer_id"]) for c in contacts})),
        ("customers.missing_required", len(customers), sum(any(c[k] is None for k in ("customer_id","joined_on","name")) for c in customers.values())),
        ("orders.orphan_customer", len(orders), sum(o["customer_id"] not in customers for o in orders.values())),
        ("orders.before_registration", len(order_customer), sum(o["ordered_on"] < customers[o["customer_id"]]["joined_on"] for o in order_customer)),
        ("returns.orphan_line", len(returns), len(returns)-len(return_lines)),
        ("returns.invalid_quantity", len(return_lines), sum(not 0 < r["quantity"] <= lines[r["line_id"]]["quantity"] for r in return_lines)),
        ("returns.before_sale", len(return_orders), sum(r["returned_on"] < orders[lines[r["line_id"]]["order_id"]]["ordered_on"] for r in return_orders)),
        ("tickets.closed_before_opened", len(closed), sum(t["closed_on"] < t["opened_on"] for t in closed)),
        ("tickets.orphan_order", len(linked), sum(t["order_id"] not in orders for t in linked)),
        ("shipments.orphan_order", len(shipments), sum(s["order_id"] not in orders for s in shipments)),
        ("shipments.delivery_before_dispatch", len(deliveries), sum(k not in dispatches or d["event_on"] < dispatches[k]["event_on"] for k,d in deliveries.items())),
    ]

    return {
        "I-P1-month": [(s,m,len(ids),len({sales[i]["customer_id"] for i in ids}),
                        sum(order_units[i] for i in ids),sum(order_revenue[i] for i in ids))
                       for (s,m),ids in sorted(month_groups.items())],
        "I-P1-unsold": sorted((i,p["name"]) for i,p in products.items() if i not in sold_products),
        "I-P1-nobuyers": sorted((i,c["name"]) for i,c in customers.items() if i not in buyers),
        "I-P1-aov": [(c,len(ids),sum(order_revenue[i] for i in ids),
                       sum(order_revenue[i] for i in ids)/len(ids))
                      for c,ids in sorted(channels.items())],
        "I-P2-offers": sorted((x["product_id"],products[x["product_id"]]["name"],
                               x["supplier_id"],suppliers[x["supplier_id"]]["name"],x["wholesale_cents"])
                              for x in offers),
        "I-P2-spend": [(s,c,len({l["po_id"] for l in rows}),sum(l["quantity"] for l in rows),
                        sum(l["quantity"]*l["unit_cost_cents"] for l in rows))
                       for (s,c),rows in sorted(spend_groups.items())],
        "I-P2-open": [(s,p,n) for (s,p),n in sorted(open_units.items())],
        "I-P2-cheapest": sorted((x["product_id"],x["supplier_id"],x["wholesale_cents"])
                                for x in offers if x["wholesale_cents"] == min_offer[x["product_id"]]),
        "I-P2-integrity": sorted((l["po_line_id"],purchase_orders[l["po_id"]]["supplier_id"],l["product_id"])
                                 for l in purchase_lines if (purchase_orders[l["po_id"]]["supplier_id"],l["product_id"]) not in offer_keys),
        "I-P3-sets": sorted((n,i) for n,ids in (("Buyers",buyers),("Support",support),("Visitors",visitors)) for i in ids),
        "I-P3-overlap": sorted([("All three",len(buyers & support & visitors)),
                                ("Any of three",len(buyers | support | visitors)),
                                ("Buyers and support",len(buyers & support)),
                                ("Buyers only",len(buyers - support - visitors))]),
        "I-P3-segment": [(n,s,c) for (n,s),c in sorted(segments.items())],
        "I-P4-campaign": sorted((cid,c["channel"],c["budget_cents"],contact_counts[cid],
                                 respondents[cid],rate(respondents[cid],contact_counts[cid]))
                                for cid,c in campaigns.items()),
        "I-P4-channel": [(c,b,n,r,rate(r,n)) for c,(b,n,r) in sorted(channel_counts.items())],
        "I-P4-above": sorted((cid,r,average) for cid,r in rates.items() if r > average),
        "I-P5-register": sorted(register),
        "I-P5-context": sorted([
            ("customers.unknown_region",len(customers),sum(c["region_id"] is None for c in customers.values())),
            ("tickets.open",len(tickets),len(tickets)-len(closed)),
            ("orders.no_settlement",len(sales),len(sales.keys()-settled)),
            ("shipments.awaiting_delivery",len(dispatches),len(dispatches.keys()-deliveries.keys())),
        ]),
    }


def assert_rows(actual, expected):
    assert len(actual) == len(expected)
    for row, reference in zip(actual, expected):
        assert len(row) == len(reference)
        for value, target in zip(row, reference):
            if isinstance(target, float):
                assert value == pytest.approx(target, rel=1e-10, abs=1e-10)
            else:
                assert value == target


@pytest.fixture(scope="module", params=[(42,1),(117,2)], ids=["standard","alternate"])
def dataset(request):
    with closing(build(seed=request.param[0], scale=request.param[1])) as db:
        expected = expected_results(db)
        db.execute("PRAGMA query_only=ON")
        yield db, expected


def test_query_inventory(dataset):
    assert len(BLOCKS) == len(QUERIES) == 17
    assert QUERIES.keys() == dataset[1].keys()


@pytest.mark.parametrize("query_id", sorted(QUERIES))
def test_intermediate_answer(dataset, query_id):
    db, expected = dataset
    assert_rows(db.execute(QUERIES[query_id]).fetchall(), expected[query_id])


def test_empty_campaigns_and_weighted_channel():
    with closing(build()) as db:
        db.execute("DELETE FROM campaign_contacts WHERE campaign_id=1")
        db.execute("DELETE FROM campaign_contacts WHERE campaign_id=2 AND customer_id NOT IN (SELECT MIN(customer_id) FROM campaign_contacts WHERE campaign_id=2)")
        expected = expected_results(db)
        for key in ("I-P4-campaign","I-P4-channel","I-P4-above"):
            assert_rows(db.execute(QUERIES[key]).fetchall(), expected[key])
        assert next(r for r in expected["I-P4-campaign"] if r[0]==1)[3:] == (0,0,None)


def test_detect_injected_quality_exceptions():
    with closing(build()) as db:
        oid = db.execute("SELECT MIN(order_id) FROM orders WHERE status='Completed'").fetchone()[0]
        db.execute("UPDATE orders SET ordered_on='1900-01-01' WHERE order_id=?", (oid,))
        db.execute("UPDATE returns SET quantity=10000 WHERE return_id=(SELECT MIN(return_id) FROM returns)")
        db.execute("UPDATE support_tickets SET closed_on='1900-01-01' WHERE ticket_id=(SELECT MIN(ticket_id) FROM support_tickets)")
        db.execute("DELETE FROM payments WHERE order_id=? AND status='Settled'", (oid,))
        results = {k:(n,e) for k,n,e in db.execute(QUERIES["I-P5-register"])}
        signals = {k:(n,e) for k,n,e in db.execute(QUERIES["I-P5-context"])}
        for key in ("orders.before_registration","returns.invalid_quantity","tickets.closed_before_opened"):
            assert results[key][1] > 0
        assert signals["orders.no_settlement"][1] > 0
        expected = expected_results(db)
        for key in ("I-P5-register","I-P5-context"):
            assert_rows(db.execute(QUERIES[key]).fetchall(), expected[key])
