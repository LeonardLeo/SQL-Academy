"""Cross-check the expanded native catalogue's SQLite baseline independently."""
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

import pytest

from academy.data import build
from academy.engine import execute, GRADE_ROWS
from academy.engines import track
from academy.test_project_walkthroughs import table
from academy.test_intermediate_walkthroughs import expected_results as intermediate, assert_rows
from academy.test_advanced_walkthroughs import expected_results as advanced
from academy.test_mastery_walkthroughs import expected_results as mastery


ADDITIONAL = [x for x in track() if int(x["id"].split("X")[1]) >= 6]


def rounded_ratio(numerator, denominator):
    if not denominator:
        return None
    return float((Decimal(numerator)/Decimal(denominator)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def expected_results(db):
    i, a, m = intermediate(db), advanced(db), mastery(db)
    products = table(db,"products")
    customers = table(db,"customers")
    active = sorted((p["product_id"],p["list_price_cents"]) for p in products if p["active"])
    active.sort(key=lambda r:(r[1],r[0]))
    region = sorted(((c["customer_id"],c["region_id"]) for c in customers
                     if c["customer_id"]<=30 or c["customer_id"]==37),
                    key=lambda r:(r[1] is None,r[1] or 0,r[0]))
    years = Counter(int(c["joined_on"][:4]) for c in customers)
    received = defaultdict(lambda:[0,0])
    for p in table(db,"purchase_orders"):
        if p["status"]=="Received":
            received[p["supplier_id"]][0]+=1
            received[p["supplier_id"]][1]+=int(p["received_on"] is not None and p["received_on"]>p["expected_on"])
    sold = {p["product_id"] for p in products} - {r[0] for r in i["I-P1-unsold"]}
    categories = defaultdict(lambda:[0,0])
    for p in products:
        categories[p["category_id"]][0]+=1
        categories[p["category_id"]][1]+=int(p["product_id"] in sold)
    campaign = [(cid,n,r,rounded_ratio(100*r,n)) for cid,_,_,n,r,_ in i["I-P4-campaign"]]
    aov = [(c,n,revenue,rounded_ratio(revenue,n)) for c,n,revenue,_ in i["I-P1-aov"]]
    months = Counter()
    for c in table(db,"calendar"):
        months[c["month"]]+=0
    for _,month,_,_,_,revenue in i["I-P1-month"]:
        months[month]+=revenue
    running=0
    running_revenue=[]
    for month,revenue in sorted(months.items()):
        running+=revenue
        running_revenue.append((month,revenue,running))
    offers=defaultdict(list)
    for o in table(db,"supplier_products"):
        offers[o["product_id"]].append((o["supplier_id"],o["wholesale_cents"]))
    ranks=[]
    for pid,rows in sorted(offers.items()):
        for sid,cost in sorted(rows,key=lambda r:(r[1],r[0])):
            lower=[v for _,v in rows if v<cost]
            ranks.append((pid,sid,cost,1+len(lower),1+len(set(lower))))
    movement=[]
    window=[]
    for row in a["A-P2-daily"]:
        day,net=row[0],row[4]
        window.append(net)
        movement.append((day,net,sum(window[-7:])))
    sessions=defaultdict(lambda:[0,0])
    for r in a["A-P4-session"]:
        sessions[r[2]][0]+=1
        sessions[r[2]][1]+=int(r[8]>=2)
    return {
        "B-X6":active[:10],
        "B-X7":region,
        "B-X8":sorted(years.items()),
        "B-X9":sorted((p["product_id"],p["name"][:7]) for p in products if p["product_id"]<=20),
        "B-X10":[(sid,*v) for sid,v in sorted(received.items())],
        "I-X6":i["I-P2-cheapest"],
        "I-X7":[(cid,*v) for cid,v in sorted(categories.items())],
        "I-X8":campaign,
        "I-X9":aov,
        "I-X10":[(s,p,stock,units) for s,p,stock,_,units,_ in m["M-P2-shortfall"]],
        "A-X6":[(r[0],r[3],r[4]) for r in a["A-P3-sla"] if r[3]],
        "A-X7":running_revenue,
        "A-X8":ranks,
        "A-X9":movement,
        "A-X10":[(source,*v) for source,v in sorted(sessions.items())],
        "M-X6":[(int(c[:4]),int(c[5:]),n,r) for c,n,r,_ in m["M-P1-cohort"]],
        "M-X7":[tuple(r[:-1]) for r in m["M-P3-funnel"]],
        "M-X8":m["M-P4-backlog"],
        "M-X9":sorted((s,revenue,margin) for s,revenue,margin,_ in m["M-P1-store"]),
        "M-X10":[tuple(r[:4]) for r in m["M-P3-campaign"]],
    }


@pytest.fixture(scope="module",params=[(42,1),(117,2)],ids=["standard","alternate"])
def dataset(request):
    with closing(build(seed=request.param[0],scale=request.param[1])) as db:
        expected=expected_results(db)
        yield db,expected


def test_native_inventory():
    items=track()
    assert len(items)==len({x["id"] for x in items})==40
    assert Counter(x["level"] for x in items)=={k:10 for k in ("Beginner","Intermediate","Advanced","Mastery")}
    assert len(ADDITIONAL)==20
    assert all(x["ordered"] and all(x[key] for key in ("prompt","note","sqlite","postgres","sqlserver")) for x in ADDITIONAL)


@pytest.mark.parametrize("item",ADDITIONAL,ids=[x["id"] for x in ADDITIONAL])
def test_independent_native_baseline(dataset,item):
    db,expected=dataset
    result=execute(db,item["sqlite"],GRADE_ROWS)
    assert_rows(result["rows"],expected[item["id"]])
