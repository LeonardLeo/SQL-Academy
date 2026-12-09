"""Independent Python oracles for complex original-course references.

Use raw training rows, not the SQL reference, views or native translations, to
establish expected analytical results on the two normal assessment datasets.
"""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from statistics import median

import pytest

from academy.data import build
from academy.engine import compare, execute, exercises, GRADE_ROWS
from academy.test_project_walkthroughs import table

IDS = ("A1-1", "A1-2", "A1-5", "A2-3", "A6-3", "A7-2",
       "M1-2", "M1-4", "M3-5", "M4-1", "M5-7", "M6-2", "M7-1", "M7-2")


def ratio(n,d):
    return float((Decimal(n)/Decimal(d)).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP))


def expectations(db):
    products=table(db,"products")
    completed={r["order_id"]:r for r in table(db,"orders") if r["status"]=="Completed"}
    lines=table(db,"order_lines")
    by_customer=defaultdict(list)
    order_net=Counter()
    by_store=defaultdict(set)
    for oid,r in completed.items():
        by_customer[r["customer_id"]].append((r["ordered_on"],oid))
        by_store[r["store_id"]].add(date.fromisoformat(r["ordered_on"]))
        order_net[oid]=0
    for line in lines:
        if line["order_id"] in completed:
            order_net[line["order_id"]]+=line["quantity"]*line["unit_price_cents"]*(100-line["discount_pct"])//100
    monthly=Counter()
    day_counts=Counter()
    for oid,r in completed.items():
        monthly[r["ordered_on"][:7]]+=order_net[oid]
        day_counts[r["ordered_on"]]+=1
    running=0
    cumulative=[]
    for month,value in sorted(monthly.items()):
        running+=value
        cumulative.append((month,value,running))
    jan=[date(2025,1,1)+timedelta(days=i) for i in range(31)]
    jan_counts=[day_counts[d.isoformat()] for d in jan]
    gaps=[(date.fromisoformat(r["closed_on"])-date.fromisoformat(r["opened_on"])).days
          for r in table(db,"support_tickets") if r["closed_on"] is not None]
    event_types=defaultdict(set)
    for event in table(db,"web_events"):
        event_types[event["session_id"]].add(event["event_type"])
    funnel=defaultdict(lambda:[0,0,0])
    for session in table(db,"web_sessions"):
        if session["session_id"] not in event_types:
            continue
        kinds=event_types[session["session_id"]]
        row=funnel[session["device"]]
        row[0]+=1;row[1]+=int("Add to cart" in kinds);row[2]+=int("Purchase" in kinds)
    cohorts=defaultdict(lambda:[0,0])
    for values in by_customer.values():
        values.sort()
        month=values[0][0][:7]
        if month>="2025-12":
            continue
        year,m=map(int,month.split("-"))
        next_month=f"{year+(m==12):04d}-{m%12+1:02d}"
        cohorts[month][0]+=1
        cohorts[month][1]+=int(any(d[:7]==next_month for d,_ in values))
    streaks=[]
    for store,days in by_store.items():
        longest=0;run=0;previous=None
        for day in sorted(days):
            run=run+1 if previous is not None and (day-previous).days==1 else 1
            longest=max(longest,run);previous=day
        streaks.append((store,longest))
    supplier=defaultdict(lambda:[0,0,0])
    for row in table(db,"purchase_orders"):
        if row["status"]!="Received":continue
        totals=supplier[row["supplier_id"]];totals[0]+=1
        if row["received_on"] is not None and row["expected_on"] is not None:
            totals[1]+=int(row["received_on"]<=row["expected_on"]);totals[2]+=1
    campaigns=defaultdict(lambda:[0,0])
    dates={cid:[day for day,_ in values] for cid,values in by_customer.items()}
    for row in table(db,"campaign_contacts"):
        totals=campaigns[row["campaign_id"]];totals[0]+=1
        start=row["contacted_on"];end=(date.fromisoformat(start)+timedelta(days=30)).isoformat()
        customer_dates=dates.get(row["customer_id"],[])
        totals[1]+=int(bisect_left(customer_dates,start)<bisect_right(customer_dates,end))
    history=defaultdict(list)
    for row in table(db,"price_history"):
        history[row["product_id"]].append((row["effective_on"],row["price_cents"]))
    for rows in history.values():rows.sort()
    order_dates={r["order_id"]:r["ordered_on"] for r in table(db,"orders")}
    prices=[]
    for line in lines:
        if line["line_id"]>100:continue
        candidates=[price for day,price in history[line["product_id"]] if day<=order_dates[line["order_id"]]]
        prices.append((line["line_id"],candidates[-1] if candidates else None))
    paid=Counter()
    for row in table(db,"payments"):
        if row["status"]=="Settled":paid[row["order_id"]]+=row["amount_cents"]
    differences=[value-paid[oid] for oid,value in order_net.items()]
    revenue=sum(order_net.values())
    return {
        "A1-1":[(cid,min(values)[1],min(values)[0]) for cid,values in by_customer.items()],
        "A1-2":[(p["product_id"],p["category_id"],1+sum(q["category_id"]==p["category_id"] and q["list_price_cents"]>p["list_price_cents"] for q in products)) for p in products],
        "A1-5":cumulative,
        "A2-3":[(d.isoformat(),jan_counts[i],sum(jan_counts[max(0,i-6):i+1])) for i,d in enumerate(jan)],
        "A6-3":[(median(gaps),)],
        "A7-2":[(device,*row) for device,row in funnel.items()],
        "M1-2":[(month,*row) for month,row in cohorts.items()],
        "M1-4":[(median(order_net.values()),)],
        "M3-5":streaks,
        "M4-1":[(sid,n,on_time if valid else None,ratio(100*on_time,valid) if valid else None) for sid,(n,on_time,valid) in supplier.items()],
        "M5-7":[(cid,*row) for cid,row in campaigns.items()],
        "M6-2":prices,
        "M7-1":[(revenue,revenue,0)],
        "M7-2":[(len(differences),sum(d>0 for d in differences),sum(d<0 for d in differences),sum(differences))],
    }


@pytest.fixture(scope="module",params=[(42,1),(117,2)],ids=["standard","alternate"])
def dataset(request):
    with closing(build(*request.param)) as db:
        yield db,expectations(db)


@pytest.mark.parametrize("exercise_id",IDS)
def test_independent_course_expectation(dataset,exercise_id):
    db,expected=dataset
    exercise=exercises()[exercise_id]
    actual=execute(db,exercise["solution"],GRADE_ROWS)
    passed,message=compare(actual,{"columns":actual["columns"],"rows":expected[exercise_id]},exercise["ordered"])
    assert passed,exercise_id+": "+message


@pytest.mark.parametrize("exercise_id",["M4-1","M4-7"])
def test_missing_receipt_dates_do_not_become_late_deliveries(exercise_id):
    """Exercise the portable CASE expressions on deliberately incomplete data."""
    from academy.engines import course_track
    port=next(item for item in course_track() if item["id"]==exercise_id)
    with closing(build(42,1)) as db:
        supplier=db.execute("SELECT supplier_id FROM purchase_orders WHERE status='Received' ORDER BY supplier_id LIMIT 1").fetchone()[0]
        db.execute("UPDATE purchase_orders SET received_on=NULL WHERE supplier_id=? AND status='Received'",(supplier,))
        expected=execute(db,port["sqlite"],GRADE_ROWS)
        if exercise_id=="M4-1":
            row=next(row for row in expected["rows"] if row[0]==supplier)
            assert row[2:] == [None,None]
        for dialect in ("postgres","sqlserver"):
            # These two translated queries use a portable SQL subset, including
            # CASE, explicit JOINs and SQLite-supported NULLS LAST. Native
            # execution itself is independently checked in the engine matrix.
            actual=execute(db,port[dialect],GRADE_ROWS)
            assert compare(actual,expected,port["ordered"])[0],dialect
