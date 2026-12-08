"""Additional synthetic operational domains, independently seeded to preserve the original facts."""
import random
from datetime import date,timedelta

def expand(db,seed,scale):
    rng=random.Random(seed+100003)
    def day(n):return (date(2023,1,1)+timedelta(days=n)).isoformat()
    def plus(value,n):return (date.fromisoformat(value)+timedelta(days=n)).isoformat()
    customers=list(db.execute("SELECT customer_id,joined_on FROM customers"))
    products=list(db.execute("SELECT product_id,list_price_cents,cost_cents FROM products"))
    orders=list(db.execute("SELECT order_id,customer_id,store_id,ordered_on,status,shipped_on FROM orders"))
    suppliers=[(i,f"Supplier {i:02}",1+(i-1)%5,rng.randint(3,21)) for i in range(1,25)]
    db.executemany("INSERT INTO suppliers VALUES(?,?,?,?)",suppliers)
    links=[(s,p[0],p[2]*rng.randint(90,110)//100) for p in products for s in rng.sample(range(1,25),3)]
    db.executemany("INSERT INTO supplier_products VALUES(?,?,?)",links)
    by_supplier={s[0]:[x for x in links if x[0]==s[0]] for s in suppliers}
    pos=[];pol=[];moves=[]
    for i in range(1,1800*scale+1):
        supplier=rng.choice(suppliers);store=rng.randint(1,12);n=rng.randint(0,1095)
        status=rng.choices(("Received","Open","Cancelled"),(85,10,5))[0]
        expected=day(n+supplier[3]);received=day(n+max(1,supplier[3]+rng.randint(-3,8))) if status=="Received" else None
        pos.append((i,supplier[0],store,day(n),expected,received,status))
        choices=by_supplier[supplier[0]]
        for _,pid,cost in rng.sample(choices,min(len(choices),rng.randint(1,5))):
            qty=rng.randint(5,60)
            pol.append((len(pol)+1,i,pid,qty,cost))
            if received:moves.append((len(moves)+1,store,pid,received,qty,"Receipt"))
    db.executemany("INSERT INTO purchase_orders VALUES(?,?,?,?,?,?,?)",pos)
    db.executemany("INSERT INTO purchase_lines VALUES(?,?,?,?,?)",pol)
    for store,pid,ordered,qty in db.execute("SELECT o.store_id,l.product_id,o.ordered_on,l.quantity FROM orders o JOIN order_lines l USING(order_id) WHERE o.status='Completed'"):
        moves.append((len(moves)+1,store,pid,ordered,-qty,"Sale"))
    for i in range(500*scale):
        moves.append((len(moves)+1,rng.randint(1,12),rng.randint(1,80),day(rng.randint(0,1095)),rng.choice((-3,-2,-1,1,2,3)),"Adjustment"))
    db.executemany("INSERT INTO stock_movements VALUES(?,?,?,?,?,?)",moves)
    tickets=[]
    for i in range(1,1500*scale+1):
        o=rng.choice(orders);opened=plus(o[3],rng.randint(0,14));closed=plus(opened,rng.randint(0,14)) if rng.random()<.85 else None
        tickets.append((i,o[1],o[0] if i%5 else None,opened,closed,rng.choice(("Delivery","Returns","Product","Payment","Account")),rng.choice(("Low","Normal","Normal","High")),rng.randint(1,5) if closed and i%4 else None))
    db.executemany("INSERT INTO support_tickets VALUES(?,?,?,?,?,?,?,?)",tickets)
    campaigns=[(i,f"Campaign {i:02}",rng.choice(("Email","Search","Social")),day((i-1)*28),day((i-1)*28+27),rng.randint(1000,12000)*100) for i in range(1,37)]
    db.executemany("INSERT INTO campaigns VALUES(?,?,?,?,?,?)",campaigns)
    contacts=[]
    for i,name,channel,start,end,budget in campaigns:
        eligible=[c for c in customers if c[1]<=end]
        for cid,joined in rng.sample(eligible,min(len(eligible),180*scale)):
            contact=max(joined,plus(start,rng.randint(0,27)))
            contacts.append((i,cid,contact,int(rng.random()<.23)))
    db.executemany("INSERT INTO campaign_contacts VALUES(?,?,?,?)",contacts)
    sessions=[];events=[]
    for sid in range(1,12000*scale+1):
        cid,joined=rng.choice(customers)
        started=max(joined,day(rng.randint(0,1095)))
        sessions.append((sid,None if sid%7==0 else cid,started,rng.choice(("Mobile","Desktop","Tablet")),rng.choice(("Direct","Search","Email","Social"))))
        pid=rng.randint(1,80)
        seq=[("Landing",None),("Product view",pid)]
        if rng.random()<.38:
            seq.append(("Add to cart",pid))
            if rng.random()<.60:
                seq.append(("Checkout",pid))
                if rng.random()<.75:seq.append(("Purchase",pid))
        if sid%11==0:seq.insert(2,("Product view",pid))
        for n,(kind,p) in enumerate(seq,1):events.append((len(events)+1,sid,n,kind,p))
    db.executemany("INSERT INTO web_sessions VALUES(?,?,?,?,?)",sessions)
    db.executemany("INSERT INTO web_events VALUES(?,?,?,?,?)",events)
    db.executemany("INSERT INTO price_history VALUES(?,?,?)",[(p,day(n),price*factor//100) for p,price,_ in products for n,factor in ((0,90),(365,95),(730,100))])
    shipments=[]
    for oid,cid,store,ordered,status,shipped in orders:
        if shipped:
            shipments.append((len(shipments)+1,oid,shipped,"Dispatched"))
            if oid%23:shipments.append((len(shipments)+1,oid,plus(shipped,rng.randint(1,6)),"Delivered"))
    db.executemany("INSERT INTO shipment_events VALUES(?,?,?,?)",shipments)
