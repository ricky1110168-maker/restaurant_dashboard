import os, sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-before-deployment")
DB = os.path.join(os.path.dirname(__file__), "restaurant.db")
MENU = [
 {"id":1,"name":"雞腿飯","price":100,"category":"主餐","emoji":"🍗"},
 {"id":2,"name":"排骨飯","price":90,"category":"主餐","emoji":"🍱"},
 {"id":3,"name":"牛肉麵","price":120,"category":"主餐","emoji":"🍜"},
 {"id":4,"name":"雞塊","price":50,"category":"點心","emoji":"🍗"},
 {"id":5,"name":"薯條","price":40,"category":"點心","emoji":"🍟"},
 {"id":6,"name":"紅茶","price":30,"category":"飲料","emoji":"🧋"},
 {"id":7,"name":"奶茶","price":40,"category":"飲料","emoji":"🥤"},
 {"id":8,"name":"布丁","price":35,"category":"甜點","emoji":"🍮"}]

def connect():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
 with connect() as c:
  c.execute("CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, customer TEXT, total INTEGER, created_at TEXT)")
  c.execute("CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY, order_id INTEGER, item_name TEXT, price INTEGER, quantity INTEGER)")
def get_cart():
 raw=session.get("cart",{}); rows=[]; total=0; count=0
 for x in MENU:
  q=int(raw.get(str(x["id"]),0))
  if q:
   sub=q*x["price"]; rows.append({**x,"quantity":q,"subtotal":sub}); total+=sub; count+=q
 return rows,total,count
@app.route("/")
def index():
 init_db(); cart,total,count=get_cart()
 with connect() as c:
  orders=c.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 6").fetchall()
  order_count=c.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
  revenue=c.execute("SELECT COALESCE(SUM(total),0) FROM orders").fetchone()[0]
 return render_template("index.html",menu=MENU,cart=cart,cart_total=total,cart_count=count,
                        order_count=order_count,revenue=revenue,recent_orders=orders)
@app.post("/add/<int:item_id>")
def add(item_id):
 if not any(x["id"]==item_id for x in MENU): return redirect(url_for("index"))
 cart=session.get("cart",{}); k=str(item_id); cart[k]=min(int(cart.get(k,0))+1,99); session["cart"]=cart
 return redirect(url_for("index")+"#menu")
@app.post("/update")
def update():
 cart=session.get("cart",{})
 for x in MENU:
  k=str(x["id"])
  try: q=int(request.form.get("q_"+k,0))
  except ValueError: q=0
  if q<=0: cart.pop(k,None)
  else: cart[k]=min(q,99)
 session["cart"]=cart
 return redirect(url_for("index")+"#cart")
@app.post("/remove/<int:item_id>")
def remove(item_id):
 cart=session.get("cart",{}); cart.pop(str(item_id),None); session["cart"]=cart
 return redirect(url_for("index")+"#cart")
@app.post("/checkout")
def checkout():
 cart,total,count=get_cart(); customer=request.form.get("customer","").strip()
 if not cart or not customer:
  flash("請確認購物車有餐點，並填寫顧客姓名。","error"); return redirect(url_for("index")+"#cart")
 now=datetime.now().strftime("%Y-%m-%d %H:%M")
 with connect() as c:
  cur=c.execute("INSERT INTO orders(customer,total,created_at) VALUES(?,?,?)",(customer,total,now))
  oid=cur.lastrowid
  for x in cart: c.execute("INSERT INTO order_items(order_id,item_name,price,quantity) VALUES(?,?,?,?)",(oid,x["name"],x["price"],x["quantity"]))
 session["cart"]={}
 return redirect(url_for("success",order_id=oid))
@app.route("/order/<int:order_id>")
def success(order_id):
 with connect() as c:
  order=c.execute("SELECT * FROM orders WHERE id=?",(order_id,)).fetchone()
  items=c.execute("SELECT * FROM order_items WHERE order_id=?",(order_id,)).fetchall()
 if not order: return redirect(url_for("index"))
 return render_template("success.html",order=order,items=items)
if __name__=="__main__":
 init_db(); app.run(debug=True)
