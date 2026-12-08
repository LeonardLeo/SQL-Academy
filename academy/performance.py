"""Repeatable before/after query-plan exercise on a larger training database."""
import argparse
import json
import statistics
import time
from contextlib import closing
from .data import build

QUERY="""SELECT o.order_id, SUM(l.quantity*l.unit_price_cents*(100-l.discount_pct)/100) AS revenue_cents
FROM orders o JOIN order_lines l USING(order_id)
WHERE o.customer_id=? AND o.ordered_on>=?
GROUP BY o.order_id ORDER BY o.order_id"""
PARAMS=(42,"2024-01-01")

def measure(scale=5,seed=42):
    with closing(build(seed,scale)) as db:
        db.execute("DROP INDEX idx_orders_customer_date")
        db.execute("DROP INDEX idx_orders_date")
        db.execute("ANALYZE")
        def sample():
            plan=[r[3] for r in db.execute("EXPLAIN QUERY PLAN "+QUERY,PARAMS)]
            rows=db.execute(QUERY,PARAMS).fetchall()
            timings=[]
            for _ in range(7):
                start=time.perf_counter()
                actual=db.execute(QUERY,PARAMS).fetchall()
                timings.append((time.perf_counter()-start)*1000)
                assert actual==rows
            return {"plan":plan,"median_ms":round(statistics.median(timings),4),"min_ms":round(min(timings),4),"max_ms":round(max(timings),4),"rows":len(rows)},rows
        before,a=sample()
        db.execute("CREATE INDEX idx_orders_customer_date ON orders(customer_id,ordered_on)")
        db.execute("ANALYZE")
        after,b=sample()
        assert a==b
        return {"seed":seed,"scale":scale,"orders":db.execute("SELECT COUNT(*) FROM orders").fetchone()[0],"order_lines":db.execute("SELECT COUNT(*) FROM order_lines").fetchone()[0],"before":before,"after":after,"equal_results":True,"query":QUERY,"parameters":PARAMS}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale",type=int,choices=range(1,21),default=5)
    parser.add_argument("--seed",type=int,default=42)
    args=parser.parse_args()
    print(json.dumps(measure(args.scale,args.seed),indent=2))
