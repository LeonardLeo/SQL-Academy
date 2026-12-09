"""Independently verify mastery reports against raw training records."""
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
import re

import pytest

from academy.data import build
from academy.test_project_walkthroughs import table
from academy.test_intermediate_walkthroughs import assert_rows, index, rate


BLOCKS = re.findall(
    r"<!-- query:([A-Za-z0-9-]+) -->\s*" + "\x60\x60\x60sql\n" +
    r"(.*?)\n" + "\x60\x60\x60",
    Path(__file__).with_name("MASTERY-WALKTHROUGHS.md").read_text(encoding="utf-8"),
    re.DOTALL,
)
QUERIES = dict(BLOCKS)


def next_month(month):
    y,m = map(int,month.split("-"))
    return f"{y+int(m==12):04d}-{m%12+1:02d}"


def elapsed(start,end):
    return (date.fromisoformat(end)-date.fromisoformat(start)).days


def expected_results(db):
    orders=index(db,"orders","order_id")
    products=index(db,"products","product_id")
    customers=index(db,"customers","customer_id")
    stores=index(db,"stores","store_id")
    lines=index(db,"order_lines","line_id")
    returns=table(db,"returns")
    returned={r["line_id"]:r["quantity"] for r in returns}
    completed={i:o for i,o in orders.items() if o["status"]=="Completed"}
    order_revenue=Counter()
    order_units=Counter()
    product_values=defaultdict(lambda:[0,0])
    store_values=defaultdict(lambda:[0,0])
    for lid,l in lines.items():
        oid=l["order_id"]
        value=l["quantity"]*l["unit_price_cents"]*(100-l["discount_pct"])//100
        order_revenue[oid]+=value
        order_units[oid]+=l["quantity"]
        if oid not in completed:
            continue
        refund=returned.get(lid,0)*l["unit_price_cents"]*(100-l["discount_pct"])//100
        adjusted=value-refund
        margin=adjusted-(l["quantity"]-returned.get(lid,0))*l["unit_cost_cents"]
        for bucket in (product_values[l["product_id"]],store_values[orders[oid]["store_id"]]):
            bucket[0]+=adjusted
            bucket[1]+=margin
    purchases=defaultdict(set)
    purchase_dates=defaultdict(list)
    buyer_values=defaultdict(lambda:[0,0,0])
    paid=Counter()
    for p in table(db,"payments"):
        if p["status"]=="Settled":
            paid[p["order_id"]]+=p["amount_cents"]
    store_audit=defaultdict(lambda:[0,0,0,0])
    for oid,o in completed.items():
        cid=o["customer_id"]
        purchases[cid].add(o["ordered_on"][:7])
        purchase_dates[cid].append(o["ordered_on"])
        for bucket,xs in ((buyer_values[cid],(1,order_revenue[oid],paid[oid])),
                         (store_audit[o["store_id"]],(1,order_revenue[oid],paid[oid],int(order_revenue[oid]!=paid[oid])))):
            for j,x in enumerate(xs):
                bucket[j]+=x
    cohort_counts=defaultdict(lambda:[0,0])
    for cid,ms in purchases.items():
        cohort=min(ms)
        if cohort<"2025-12":
            cohort_counts[cohort][0]+=1
            cohort_counts[cohort][1]+=int(next_month(cohort) in ms)
    cohorts=[(c,n,r,rate(r,n)) for c,(n,r) in sorted(cohort_counts.items())]

    product_ranks=[]
    cats=defaultdict(list)
    for pid,p in products.items():
        cats[p["category_id"]].append(pid)
    for cat,ids in sorted(cats.items()):
        for pid in sorted(ids,key=lambda i:(-product_values[i][0],i)):
            rev,margin=product_values[pid]
            product_ranks.append((cat,pid,rev,margin,1+sum(product_values[i][0]>rev for i in ids)))
    store_ranks=[]
    for sid in sorted(stores,key=lambda i:(-store_values[i][0],i)):
        rev,margin=store_values[sid]
        store_ranks.append((sid,rev,margin,1+sum(store_values[i][0]>rev for i in stores)))
    exposure=[(cid,*buyer_values[cid],buyer_values[cid][1]-buyer_values[cid][2]) for cid in sorted(customers)]
    top=[]
    for pos,cid in enumerate(sorted((i for i,v in buyer_values.items() if v[0]),key=lambda i:(-buyer_values[i][1],i))[:20],1):
        n,rev,p=buyer_values[cid]
        top.append((cid,n,rev,p,rev-p,pos))

    suppliers=index(db,"suppliers","supplier_id")
    pos=index(db,"purchase_orders","po_id")
    received=Counter()
    on_time=Counter()
    units=Counter()
    spend=Counter()
    open_units=Counter()
    offers=table(db,"supplier_products")
    min_offer={}
    keys=set()
    for o in offers:
        pid=o["product_id"]
        min_offer[pid]=min(o["wholesale_cents"],min_offer.get(pid,o["wholesale_cents"]))
        keys.add((o["supplier_id"],pid))
    coverage=defaultdict(lambda:[0,0])
    for p in pos.values():
        if p["status"]=="Received" and p["received_on"] is not None:
            received[p["supplier_id"]]+=1
            on_time[p["supplier_id"]]+=int(p["received_on"]<=p["expected_on"])
    for l in table(db,"purchase_lines"):
        p=pos[l["po_id"]]
        sid=p["supplier_id"]
        coverage[sid][0]+=1
        coverage[sid][1]+=int((sid,l["product_id"]) not in keys)
        if p["status"]=="Received":
            units[sid]+=l["quantity"]
            spend[sid]+=l["quantity"]*l["unit_cost_cents"]
        elif p["status"]=="Open":
            open_units[p["store_id"],l["product_id"]]+=l["quantity"]
    scores={i:on_time[i]/received[i] for i in suppliers if received[i]}
    # Compare fractions exactly when calculating competition rank.
    scorecard=[]
    for i,s in sorted(suppliers.items()):
        rank=1+sum(suppliers[j]["region_id"]==s["region_id"] and
                   on_time[j]*received[i]>on_time[i]*received[j] for j in scores) if i in scores else None
        scorecard.append((i,s["region_id"],received[i],on_time[i],scores.get(i),
                          units[i],spend[i],spend[i]/units[i] if units[i] else None,rank))
    planning=[]
    scenario=[]
    for i in sorted(table(db,"inventory"),key=lambda r:(r["store_id"],r["product_id"])):
        sid,pid=i["store_id"],i["product_id"]
        n=open_units[sid,pid]
        short=max(i["reorder_point"]-i["stock"]-n,0)
        planning.append((sid,pid,i["stock"],i["reorder_point"],n,short))
        if short:
            cost=min_offer.get(pid)
            scenario.append((sid,pid,short,cost,short*cost if cost is not None else None))

    events=defaultdict(list)
    for e in table(db,"web_events"):
        events[e["session_id"]].append((e["event_no"],e["event_type"]))
    sequences=[]
    source_counts=defaultdict(lambda:[0,0,0,0,0])
    visits=defaultdict(list)
    for s in sorted(table(db,"web_sessions"),key=lambda r:r["session_id"]):
        stages=[None]*4
        stage_names=("Product view","Add to cart","Checkout","Purchase")
        current=0
        for n,kind in sorted(events[s["session_id"]]):
            if current<4 and kind==stage_names[current]:
                stages[current]=n
                current+=1
        sequences.append((s["session_id"],s["device"],s["source"],*stages))
        counts=source_counts[s["source"]]
        counts[0]+=1
        for j,n in enumerate(stages,1):
            counts[j]+=int(n is not None)
        if s["customer_id"] is not None:
            visits[s["customer_id"]].append(s["started_on"][:7])
    funnel=[(s,*v,rate(v[-1],v[0])) for s,v in sorted(source_counts.items())]
    visitor_cohorts=defaultdict(lambda:[0,0,0])
    for ms in visits.values():
        first=min(ms)
        if first<"2025-12":
            v=visitor_cohorts[first]
            v[0]+=1
            v[1]+=int(len(ms)>=2)
            v[2]+=int(next_month(first) in ms)
    campaigns=index(db,"campaigns","campaign_id")
    contacts=table(db,"campaign_contacts")
    campaign_counts=defaultdict(lambda:[0,0,0])
    for c in contacts:
        start=date.fromisoformat(c["contacted_on"])
        end=start+timedelta(days=30)
        if end>date(2025,12,31):
            continue
        v=campaign_counts[c["campaign_id"]]
        v[0]+=1
        v[1]+=c["responded"]
        v[2]+=int(any(start.isoformat()<=d<=end.isoformat() for d in purchase_dates[c["customer_id"]]))
    campaign_results=[]
    for cid in sorted(campaigns):
        n,r,b=campaign_counts[cid]
        campaign_results.append((cid,n,r,b,rate(r,n),rate(b,n)))

    prices=defaultdict(list)
    for p in table(db,"price_history"):
        prices[p["product_id"]].append((p["effective_on"],p["price_cents"]))
    intervals=[]
    for pid,rs in sorted(prices.items()):
        rs.sort()
        intervals.extend((pid,d,rs[j+1][0] if j+1<len(rs) else None,p) for j,(d,p) in enumerate(rs))
    asof=[]
    for lid,l in sorted(lines.items()):
        pid=l["product_id"]
        d=orders[l["order_id"]]["ordered_on"]
        qualifying=[p for day,p in prices[pid] if day<=d]
        reference=qualifying[-1] if qualifying else None
        asof.append((lid,pid,d,l["unit_price_cents"],reference,
                     l["unit_price_cents"]-reference if reference is not None else None))
    month_end={}
    for c in table(db,"calendar"):
        month_end[c["month"]]=max(c["day"],month_end.get(c["month"],c["day"]))
    tickets=table(db,"support_tickets")
    backlog=[(m,sum(t["opened_on"]<=end and (t["closed_on"] is None or t["closed_on"]>end) for t in tickets))
             for m,end in sorted(month_end.items())]
    delivered={s["order_id"]:s["event_on"] for s in table(db,"shipment_events") if s["event_type"]=="Delivered"}
    windows=[]
    for t in sorted(tickets,key=lambda r:r["ticket_id"]):
        oid=t["order_id"]
        d=delivered.get(oid)
        days=elapsed(d,t["opened_on"]) if d is not None else None
        status=("Unlinked" if oid is None else "No delivery" if d is None else
                "Before delivery" if days<0 else "Within 7 days" if days<=7 else "After 7 days")
        windows.append((t["ticket_id"],oid,t["opened_on"],d,days,status))
    # Compare the independently computed line facts with the actual derived view.
    views=index(db,"order_values","order_id")
    exceptions=sum(i not in views or views[i]["net_cents"]!=order_revenue[i] or views[i]["units"]!=order_units[i] for i in orders)

    return {
        "M-P1-cohort":cohorts,
        "M-P1-product":product_ranks,
        "M-P1-store":store_ranks,
        "M-P1-exposure":exposure,
        "M-P1-top":top,
        "M-P2-score":scorecard,
        "M-P2-shortfall":planning,
        "M-P2-scenario":scenario,
        "M-P3-sequence":sequences,
        "M-P3-funnel":funnel,
        "M-P3-cohort":[(m,*v) for m,v in sorted(visitor_cohorts.items())],
        "M-P3-campaign":campaign_results,
        "M-P4-intervals":intervals,
        "M-P4-asof":asof,
        "M-P4-backlog":backlog,
        "M-P4-window":windows,
        "M-P5-lines":[(len(orders),exceptions)],
        "M-P5-settlement":[(s,*v) for s,v in sorted(store_audit.items())],
        "M-P5-offers":[(s,*v) for s,v in sorted(coverage.items())],
        "M-P5-contact":[(len(contacts),len(contacts)-len({(c["campaign_id"],c["customer_id"]) for c in contacts}))],
        "M-P5-return":[(len(returns),sum(r["line_id"] not in lines or not 0<r["quantity"]<=lines[r["line_id"]]["quantity"] for r in returns))],
    }


@pytest.fixture(scope="module",params=[(42,1),(117,2)],ids=["standard","alternate"])
def dataset(request):
    with closing(build(seed=request.param[0],scale=request.param[1])) as db:
        expected=expected_results(db)
        db.execute("PRAGMA query_only=ON")
        yield db,expected


def test_mastery_inventory(dataset):
    assert len(BLOCKS)==len(QUERIES)==21
    assert QUERIES.keys()==dataset[1].keys()


@pytest.mark.parametrize("query_id",sorted(QUERIES))
def test_mastery_answer(dataset,query_id):
    db,expected=dataset
    assert_rows(db.execute(QUERIES[query_id]).fetchall(),expected[query_id])


def check(db,keys):
    expected=expected_results(db)
    for k in keys:
        assert_rows(db.execute(QUERIES[k]).fetchall(),expected[k])


def test_ordered_sequence_rejects_premature_purchase():
    with closing(build()) as db:
        db.execute("DELETE FROM web_events WHERE session_id IN (1,2)")
        db.executemany("INSERT INTO web_events(session_id,event_no,event_type,product_id) VALUES(?,?,?,1)",
                       [(1,1,"Purchase"),(1,2,"Product view"),(1,3,"Checkout"),(1,4,"Add to cart"),
                        (2,1,"Purchase"),(2,2,"Product view"),(2,3,"Add to cart"),(2,4,"Checkout"),(2,5,"Purchase")])
        check(db,["M-P3-sequence","M-P3-funnel"])
        rows={r[0]:r for r in db.execute(QUERIES["M-P3-sequence"])}
        assert rows[1][3:]==(2,4,None,None)
        assert rows[2][3:]==(2,3,4,5)


def test_missing_offer_retains_unpriced_shortfall():
    with closing(build()) as db:
        db.execute("DELETE FROM supplier_products WHERE product_id=1")
        db.execute("DELETE FROM purchase_lines WHERE product_id=1 AND po_id IN (SELECT po_id FROM purchase_orders WHERE status='Open')")
        db.execute("UPDATE inventory SET stock=0,reorder_point=10 WHERE product_id=1 AND store_id=1")
        check(db,["M-P2-shortfall","M-P2-scenario","M-P5-offers"])
        row=next(r for r in db.execute(QUERIES["M-P2-scenario"]) if r[:2]==(1,1))
        assert row==(1,1,10,None,None)


def test_asof_boundary_and_missing_reference():
    with closing(build()) as db:
        lid,pid,oid=db.execute("SELECT line_id,product_id,order_id FROM order_lines ORDER BY line_id LIMIT 1").fetchone()
        db.execute("DELETE FROM price_history WHERE product_id=?",(pid,))
        db.executemany("INSERT INTO price_history VALUES(?,?,?)",[(pid,"2024-01-01",111),(pid,"2025-01-01",222)])
        for d,p in [("2023-12-31",None),("2024-01-01",111),("2025-01-01",222)]:
            db.execute("UPDATE orders SET ordered_on=? WHERE order_id=?",(d,oid))
            row=next(r for r in db.execute(QUERIES["M-P4-asof"]) if r[0]==lid)
            assert row[4]==p
        check(db,["M-P4-intervals","M-P4-asof"])


def test_return_quantity_exception_and_composite_contacts():
    with closing(build()) as db:
        db.execute("UPDATE returns SET quantity=999999 WHERE return_id=(SELECT MIN(return_id) FROM returns)")
        check(db,["M-P5-return","M-P5-contact"])
        assert db.execute(QUERIES["M-P5-return"]).fetchone()[1]==1
        assert db.execute(QUERIES["M-P5-contact"]).fetchone()[1]==0
