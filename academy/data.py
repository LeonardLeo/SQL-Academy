"""Deterministic synthetic retail training data, with no real personal information."""
import random
import sqlite3
from datetime import date,timedelta
from pathlib import Path

ROOT=Path(__file__).resolve().parent
START=date(2023,1,1)
END=date(2025,12,31)
DEFAULT_SEED=42
DATA_VERSION=2

def day(n):
    return (START+timedelta(days=n)).isoformat()

def build(seed=DEFAULT_SEED,scale=1):
    if not isinstance(scale,int) or not 1<=scale<=20:
        raise ValueError("scale must be an integer from 1 to 20")
    rng=random.Random(seed)
    db=sqlite3.connect(":memory:",check_same_thread=False)
    db.executescript((ROOT/"schema.sql").read_text())
    db.executemany("INSERT INTO regions VALUES(?,?)",enumerate(("North","South","East","West","Central"),1))
    db.executemany("INSERT INTO categories VALUES(?,?)",enumerate(("Computing","Audio","Home","Gaming","Office","Outdoor","Accessories","Mobile"),1))
    customers=[(i,f"Customer {i:04}",None if i%37==0 else rng.randint(1,5),day(rng.randint(-365,500)),rng.choice(("Consumer","Consumer","Business","Education"))) for i in range(1,1200*scale+1)]
    db.executemany("INSERT INTO customers VALUES(?,?,?,?,?)",customers)
    products=[]
    for i in range(1,81):
        price=rng.randrange(10,401)*100
        products.append((i,f"Product {i:03}",(i-1)%8+1,price,price*rng.randint(45,80)//100,0 if i%19==0 else 1))
    db.executemany("INSERT INTO products VALUES(?,?,?,?,?,?)",products)
    db.executemany("INSERT INTO stores VALUES(?,?,?)",[(i,f"Store {i:02}",(i-1)%5+1) for i in range(1,13)])
    employees=[(1,"Director",None,None,day(-900))]
    employees.extend((i,f"Manager {i-1:02}",1,i-1,day(-500+i)) for i in range(2,14))
    employees.extend((i,f"Employee {i:02}",(i-14)%12+2,(i-14)%12+1,day(-200+i)) for i in range(14,62))
    db.executemany("INSERT INTO employees VALUES(?,?,?,?,?)",employees)
    days=(END-START).days+1
    db.executemany("INSERT INTO calendar VALUES(?,?,?,?)",[(d.isoformat(),d.strftime("%Y-%m"),d.year,(d.month-1)//3+1) for d in (START+timedelta(days=i) for i in range(days))])
    orders=[];lines=[];payments=[];returns=[]
    active_customers=customers[:int(len(customers)*.88)]
    # A small repeat-buyer segment and a deliberately unsold product provide useful edge cases.
    for oid in range(1,6000*scale+1):
        customer=rng.choice(active_customers[:100] if rng.random()<.25 else active_customers)
        joined=(date.fromisoformat(customer[3])-START).days
        n=rng.randint(max(0,joined),days-1)
        store=rng.randint(1,12)
        channel=rng.choices(("Online","Store","Phone"),(55,35,10))[0]
        status=rng.choices(("Completed","Cancelled","Pending"),(88,8,4))[0]
        shipping=None if channel=="Store" or status!="Completed" else rng.choice(("Standard","Express","Collection"))
        shipped=day(n+rng.randint(0,7)) if shipping else None
        employee=None if channel=="Online" else 14+(store-1)+12*rng.randint(0,3)
        orders.append((oid,customer[0],store,employee,day(n),channel,status,shipping,shipped))
        total=0
        for product in rng.sample(products[:76],rng.choices((1,2,3,4,5),(25,30,25,15,5))[0]):
            qty=rng.choices((1,2,3,4),(55,30,10,5))[0]
            discount=rng.choices((0,5,10,20),(60,15,20,5))[0]
            lid=len(lines)+1
            lines.append((lid,oid,product[0],qty,product[3],product[4],discount))
            total+=qty*product[3]*(100-discount)//100
            if status=="Completed" and rng.random()<.065:
                returns.append((len(returns)+1,lid,day(n+rng.randint(8,45)),rng.randint(1,qty),rng.choice(("Damaged","Changed mind","Incorrect item"))))
        if status=="Completed":
            if oid%31==0:
                payments.append((len(payments)+1,oid,day(n),total,"Card","Failed"))
            # Split settlement creates a one-to-many join trap.
            amount=total//2 if oid%7==0 else total
            # A few intentionally incomplete settlements are retained for reconciliation.
            if oid%53==0: amount=max(1,amount-100)
            payments.append((len(payments)+1,oid,day(n),amount,"Card","Settled"))
            if oid%7==0:
                payments.append((len(payments)+1,oid,day(n),total-total//2,"Gift card","Settled"))
        elif oid%5==0:
            payments.append((len(payments)+1,oid,day(n),total,"Card","Failed"))
    for table,rows,n in (("orders",orders,9),("order_lines",lines,7),("payments",payments,6),("returns",returns,5)):
        db.executemany(f"INSERT INTO {table} VALUES("+",".join("?"*n)+")",rows)
    db.executemany("INSERT INTO inventory VALUES(?,?,?,?)",[(s,p[0],rng.randint(0,80),rng.choice((5,10,15))) for s in range(1,13) for p in products])
    from .expansion import expand
    db.executescript((ROOT/'expansion.sql').read_text())
    expand(db,seed,scale)
    db.commit()
    return db

def describe(db):
    tables=[]
    for name,kind in db.execute("SELECT name,type FROM sqlite_schema WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%' ORDER BY type,name"):
        cols=[{"name":r[1],"type":r[2] or "derived","nullable":not bool(r[3] or r[5]),"pk":r[5]} for r in db.execute(f"PRAGMA table_info({name})")]
        fk=[]
        for r in db.execute(f"PRAGMA foreign_key_list({name})"):
            target=r[4] or next(c[1] for c in db.execute(f"PRAGMA table_info({r[2]})") if c[5]==r[1]+1)
            fk.append({"column":r[3],"table":r[2],"target":target})
        tables.append({"name":name,"kind":kind,"rows":db.execute(f"SELECT count(*) FROM {name}").fetchone()[0],"columns":cols,"foreign_keys":fk})
    return tables
