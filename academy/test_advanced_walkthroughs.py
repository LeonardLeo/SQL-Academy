"""Verify the advanced walkthroughs against independent Python calculations."""
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date
from pathlib import Path
import re
from statistics import median

import pytest

from academy.data import build
from academy.test_project_walkthroughs import table
from academy.test_intermediate_walkthroughs import assert_rows, index, rate


BLOCKS = re.findall(
    r"<!-- query:([A-Za-z0-9-]+) -->\s*" + "\x60\x60\x60sql\n" +
    r"(.*?)\n" + "\x60\x60\x60",
    Path(__file__).with_name("ADVANCED-WALKTHROUGHS.md").read_text(encoding="utf-8"),
    re.DOTALL,
)
QUERIES = dict(BLOCKS)


def elapsed(start, end):
    return (date.fromisoformat(end) - date.fromisoformat(start)).days


def expected_results(db):
    orders = index(db,"orders","order_id")
    products = index(db,"products","product_id")
    lines = index(db,"order_lines","line_id")
    paid_by_order = defaultdict(list)
    sales = {i:o for i,o in orders.items() if o["status"]=="Completed"}
    lines_by_order = defaultdict(list)
    revenue = Counter()
    sold = Counter()
    returns = Counter()
    for l in lines.values():
        if l["order_id"] in sales:
            cents = l["quantity"] * l["unit_price_cents"] * (100-l["discount_pct"]) // 100
            lines_by_order[l["order_id"]].append(cents)
            revenue[l["product_id"]] += cents
            sold[l["product_id"]] += l["quantity"]
    for p in table(db,"payments"):
        if p["status"]=="Settled":
            paid_by_order[p["order_id"]].append(p["amount_cents"])
    for r in table(db,"returns"):
        l = lines[r["line_id"]]
        if l["order_id"] in sales:
            returns[l["product_id"]] += r["quantity"]
    audit, fanout = [], []
    store_audit = defaultdict(lambda:[0,0,0,0])
    for oid,o in sorted(sales.items()):
        ls, ps = lines_by_order[oid], paid_by_order[oid]
        rev, paid = sum(ls), sum(ps)
        diff = rev-paid
        audit.append((oid,o["store_id"],rev,paid,diff))
        v = store_audit[o["store_id"]]
        for j,x in enumerate((1,rev,paid,diff)):
            v[j] += x
        if ls:
            naive_rows = [(l,p) for l in ls for p in (ps or [0])]
            nr = sum(l for l,p in naive_rows)
            np = sum(p for l,p in naive_rows)
            if len(naive_rows)!=len(ls) or np!=paid:
                fanout.append((oid,len(ls),len(ps),len(naive_rows),nr,rev,np,paid))
    exceptions = [(*r,i) for i,r in enumerate(
        sorted((r for r in audit if r[-1]),key=lambda r:(-abs(r[-1]),r[0])),1)]
    movements = defaultdict(lambda:[0,0,0,0])
    for m in table(db,"stock_movements"):
        if (m["store_id"],m["product_id"])!=(1,1):
            continue
        v = movements[m["moved_on"]]
        v[3] += m["delta"]
        if m["reason"]=="Receipt":
            v[0] += m["delta"]
        elif m["reason"]=="Sale":
            v[1] -= m["delta"]
        elif m["reason"]=="Adjustment":
            v[2] += m["delta"]
    daily, history, running, months = [], [], 0, Counter()
    for c in sorted(table(db,"calendar"),key=lambda c:c["day"]):
        rec, sales_units, adj, net = movements[c["day"]]
        history.append(sales_units)
        running += net
        months[c["month"]] += sales_units
        daily.append((c["day"],rec,sales_units,adj,net,sum(history[-7:]),running))
    peak = max((abs(r[4]) for r in daily),default=0)
    monthly = []
    previous = None
    for m,n in sorted(months.items()):
        change = n-previous if previous is not None else None
        monthly.append((m,n,previous,change,rate(change,previous) if previous else None))
        previous=n

    priority = defaultdict(list)
    durations = []
    for t in table(db,"support_tickets"):
        d = elapsed(t["opened_on"],t["closed_on"]) if t["closed_on"] is not None else None
        priority[t["priority"]].append(d)
        if d is not None and d>=0:
            durations.append((t["ticket_id"],t["priority"],d))
    sla = []
    for p,ds in sorted(priority.items()):
        closed = [d for d in ds if d is not None]
        valid = [d for d in closed if d>=0]
        on_time = sum(d<=3 for d in valid)
        sla.append((p,len(ds),len(closed),len(valid),on_time,len(closed)-len(valid),
                    rate(len(closed),len(ds)),rate(on_time,len(valid))))
    duration_counts = Counter(r[2] for r in durations)
    longest = sorted((*r,1+sum(n for d,n in duration_counts.items() if d>r[2])) for r in durations)
    longest.sort(key=lambda r:(r[-1],r[0]))
    dispatch, delivery = {}, {}
    for s in table(db,"shipment_events"):
        if s["event_type"]=="Dispatched":
            dispatch[s["order_id"]]=s["event_on"]
        else:
            delivery[s["order_id"]]=s["event_on"]
    transit, by_store = [], defaultdict(list)
    for oid,d in dispatch.items():
        a=delivery.get(oid)
        days=elapsed(d,a) if a is not None else None
        status="Undelivered" if days is None else "Invalid chronology" if days<0 else "Delivered"
        row=(orders[oid]["store_id"],oid,d,a,days if status=="Delivered" else None,status)
        transit.append(row)
        by_store[row[0]].append(row)
    store_transit=[]
    for s,rows in sorted(by_store.items()):
        counts=Counter(r[-1] for r in rows)
        ds=[r[-2] for r in rows if r[-1]=="Delivered"]
        store_transit.append((s,len(rows),counts["Delivered"],counts["Undelivered"],
                              counts["Invalid chronology"],sum(ds)/len(ds) if ds else None))

    event_types=defaultdict(Counter)
    for e in table(db,"web_events"):
        event_types[e["session_id"]][e["event_type"]]+=1
    session_rows=[]
    grouped=defaultdict(list)
    by_month=defaultdict(list)
    by_source=defaultdict(list)
    for s in table(db,"web_sessions"):
        kinds=event_types[s["session_id"]]
        r=(s["session_id"],s["device"],s["source"],s["started_on"][:7],
           *(int(kinds[k]>0) for k in ("Product view","Add to cart","Checkout","Purchase")),
           kinds["Product view"])
        session_rows.append(r)
        grouped[r[1],r[2]].append(r)
        by_month[r[3]].append(r)
        by_source[r[2]].append(r)
    stage_summary=[]
    for (d,s),rs in sorted(grouped.items()):
        counts=[sum(r[i] for r in rs) for i in range(4,8)]
        abandoned=sum(r[6]==1 and r[7]==0 for r in rs)
        repeated=sum(r[8]>1 for r in rs)
        stage_summary.append((d,s,len(rs),*counts,abandoned,repeated,rate(abandoned,counts[2])))
    month_conversion=[(m,len(rs),sum(r[7] for r in rs),rate(sum(r[7] for r in rs),len(rs)))
                      for m,rs in sorted(by_month.items())]
    sources=[(s,len(rs),sum(r[7] for r in rs),rate(sum(r[7] for r in rs),len(rs)))
             for s,rs in by_source.items()]
    source_ranks=[(*r,i) for i,r in enumerate(sorted(sources,key=lambda r:(-r[3],r[0])),1)]

    categories=defaultdict(list)
    for pid,p in products.items():
        categories[p["category_id"]].append((pid,revenue[pid]))
    rankings=[]
    for c,rs in sorted(categories.items()):
        for pos,(pid,value) in enumerate(sorted(rs,key=lambda r:(-r[1],r[0])),1):
            higher=[v for _,v in rs if v>value]
            rankings.append((c,pid,value,1+len(higher),1+len(set(higher)),pos))
    offers=defaultdict(list)
    for x in table(db,"supplier_products"):
        offers[x["product_id"]].append((x["supplier_id"],x["wholesale_cents"]))
    percentile=[]
    for pid,rs in sorted(offers.items()):
        for sid,price in sorted(rs,key=lambda r:(r[1],r[0])):
            lower=sum(v<price for _,v in rs)
            percentile.append((pid,sid,price,lower+1,lower/(len(rs)-1) if len(rs)>1 else 0.0))

    return {
        "A-P1-order":audit,
        "A-P1-store":[(s,*v) for s,v in sorted(store_audit.items())],
        "A-P1-returns":[(i,sold[i],returns[i],rate(returns[i],sold[i])) for i in sorted(products)],
        "A-P1-fanout":fanout,
        "A-P1-exceptions":exceptions,
        "A-P2-daily":daily,
        "A-P2-peak":[(r[0],r[4]) for r in daily if peak and abs(r[4])==peak],
        "A-P2-month":monthly,
        "A-P3-sla":sla,
        "A-P3-median":[(median([r[2] for r in durations]) if durations else None,)],
        "A-P3-longest":longest,
        "A-P3-transit":sorted(transit),
        "A-P3-store":store_transit,
        "A-P4-session":sorted(session_rows),
        "A-P4-device-source":stage_summary,
        "A-P4-month":month_conversion,
        "A-P4-source-rank":source_ranks,
        "A-P5-ranks":rankings,
        "A-P5-top":[(r[0],r[1],r[2],r[5]) for r in rankings if r[5]<=3],
        "A-P5-percentile":percentile,
    }


@pytest.fixture(scope="module",params=[(42,1),(117,2)],ids=["standard","alternate"])
def dataset(request):
    with closing(build(seed=request.param[0],scale=request.param[1])) as db:
        expected=expected_results(db)
        db.execute("PRAGMA query_only=ON")
        yield db,expected


def test_advanced_inventory(dataset):
    assert len(BLOCKS)==len(QUERIES)==20
    assert QUERIES.keys()==dataset[1].keys()


@pytest.mark.parametrize("query_id",sorted(QUERIES))
def test_advanced_answer(dataset,query_id):
    db,expected=dataset
    assert_rows(db.execute(QUERIES[query_id]).fetchall(),expected[query_id])


def check(db, keys):
    expected=expected_results(db)
    for k in keys:
        assert_rows(db.execute(QUERIES[k]).fetchall(),expected[k])


def test_settlement_missing_and_equal_payments():
    with closing(build()) as db:
        oid=db.execute("SELECT MIN(order_id) FROM orders WHERE status='Completed'").fetchone()[0]
        db.execute("DELETE FROM payments WHERE order_id=?",(oid,))
        check(db,["A-P1-order","A-P1-store","A-P1-fanout","A-P1-exceptions"])
        row=next(r for r in db.execute(QUERIES["A-P1-order"]) if r[0]==oid)
        assert row[3]==0 and row[4]==row[2]
        o=db.execute("SELECT ordered_on FROM orders WHERE order_id=?",(oid,)).fetchone()[0]
        db.executemany("INSERT INTO payments(order_id,paid_on,amount_cents,method,status) VALUES(?,?,?,?,?)",
                       [(oid,o,100,"Card","Settled"),(oid,o,100,"Gift card","Settled")])
        check(db,["A-P1-order","A-P1-store","A-P1-fanout","A-P1-exceptions"])
        assert next(r for r in db.execute(QUERIES["A-P1-order"]) if r[0]==oid)[3]==200


def test_quiet_inventory_calendar():
    with closing(build()) as db:
        db.execute("DELETE FROM stock_movements WHERE store_id=1 AND product_id=1")
        check(db,["A-P2-daily","A-P2-peak","A-P2-month"])
        assert all(r[1:]==(0,0,0,0,0,0) for r in db.execute(QUERIES["A-P2-daily"]))


def test_open_tickets_and_invalid_delivery():
    with closing(build()) as db:
        db.execute("UPDATE support_tickets SET closed_on=NULL")
        oid=db.execute("SELECT MIN(order_id) FROM shipment_events WHERE event_type='Delivered'").fetchone()[0]
        db.execute("UPDATE shipment_events SET event_on='1900-01-01' WHERE order_id=? AND event_type='Delivered'",(oid,))
        check(db,["A-P3-sla","A-P3-median","A-P3-longest","A-P3-transit","A-P3-store"])
        assert db.execute(QUERIES["A-P3-median"]).fetchone()==(None,)
        assert any(r[1]==oid and r[-1]=="Invalid chronology" and r[-2] is None for r in db.execute(QUERIES["A-P3-transit"]))


def test_empty_session_and_nonnested_flags():
    with closing(build()) as db:
        db.execute("DELETE FROM web_events WHERE session_id IN (1,2)")
        db.execute("INSERT INTO web_events(session_id,event_no,event_type,product_id) VALUES(2,1,'Purchase',1)")
        check(db,["A-P4-session","A-P4-device-source","A-P4-month","A-P4-source-rank"])
        rows={r[0]:r for r in db.execute(QUERIES["A-P4-session"])}
        assert rows[1][4:]==(0,0,0,0,0)
        assert rows[2][4:]==(0,0,0,1,0)


def test_price_percentile_ties_and_singleton():
    with closing(build()) as db:
        db.execute("UPDATE supplier_products SET wholesale_cents=100 WHERE product_id=1")
        db.execute("DELETE FROM supplier_products WHERE product_id=2 AND supplier_id<>(SELECT MIN(supplier_id) FROM supplier_products WHERE product_id=2)")
        check(db,["A-P5-percentile"])
        assert all(r[3:]==(1,0.0) for r in db.execute(QUERIES["A-P5-percentile"]) if r[0] in (1,2))
