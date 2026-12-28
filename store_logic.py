import csv
import os
import store_logic as logic

passed = 0
total = 0

def run_test(name, fn):
    global passed, total
    total += 1
    try:
        fn()
        passed += 1
        print(f"PASS  | {name}")
    except Exception as e:
        print(f"FAIL  | {name}  -->  {e}")

def clean():
    for f in ["products.csv", "orders.csv", "product_999.png"]:
        if os.path.exists(f):
            os.remove(f)

clean()

# 1. ADMIN_PASSWORD
def t_admin():
    assert hasattr(logic, "ADMIN_PASSWORD") and isinstance(logic.ADMIN_PASSWORD, str) and logic.ADMIN_PASSWORD != ""

# 2. OutOfStockError
def t_error():
    assert issubclass(logic.OutOfStockError, Exception)

# 3. Product (init, get_stock, set_stock, reduce_stock)
def t_product():
    p = logic.Product("101", "Watch", "Wearable", "1000", "3", "Smartwatch")
    assert p.pid == 101 and p.price == 1000.0 and p.get_stock() == 3 and p.image == ""
    p.set_stock(5)
    assert p.get_stock() == 5
    p.reduce_stock(2)
    assert p.get_stock() == 3
    try:
        p.reduce_stock(10)
        raise AssertionError("reduce_stock ne OutOfStockError raise nahi kiya")
    except logic.OutOfStockError:
        pass

# 4. save_products()
def t_save_products():
    items = [logic.Product(101, "Test Item", "Tech", 999, 4, "Demo", "")]
    logic.save_products(items)
    assert os.path.exists("products.csv"), "products.csv file nahi bani"
    with open("products.csv", "r") as f:
        rows = list(csv.reader(f))
    assert len(rows) == 1 and len(rows[0]) == 7

# 5. load_products() (dono cases: bina file ke default + CSV se read)
def t_load_products():
    if os.path.exists("products.csv"): os.remove("products.csv")
    items = logic.load_products()
    assert len(items) == 3 and [p.pid for p in items] == [101, 102, 103]
    again = logic.load_products()
    assert len(again) == 3 and again[0].name == items[0].name

# 6. save_image()
def t_save_image():
    class FakePhoto:
        def getbuffer(self): return b"fake_image_bytes"
    path = logic.save_image(FakePhoto(), 999)
    assert path == "product_999.png" and os.path.exists(path)

# 7. linear_search()
def t_linear_search():
    items = [
        logic.Product(101, "Studio Headphones", "Audio", 2499, 5, "A"),
        logic.Product(102, "Pulse Watch", "Wearable", 3999, 4, "B"),
        logic.Product(103, "KeyPro 65", "Tech", 4500, 3, "C"),
    ]
    assert len(logic.linear_search(items, "watch")) == 1
    assert len(logic.linear_search(items, "AUDIO")) == 1
    assert len(logic.linear_search(items, "notfound")) == 0

# 8. binary_search()
def t_binary_search():
    items = [
        logic.Product(101, "A", "Audio", 1000, 5, ""),
        logic.Product(102, "B", "Tech", 2000, 4, ""),
        logic.Product(103, "C", "Tech", 3000, 3, ""),
    ]
    assert logic.binary_search(items, 101).pid == 101
    assert logic.binary_search(items, 103).pid == 103
    assert logic.binary_search(items, 999) is None

# 9. delete_product()
def t_delete_product():
    items = [
        logic.Product(101, "A", "Audio", 1000, 5, ""),
        logic.Product(102, "B", "Tech", 2000, 4, ""),
        logic.Product(103, "C", "Tech", 3000, 3, ""),
    ]
    logic.delete_product(items, 102)
    assert len(items) == 2 and logic.binary_search(items, 102) is None

# 10. partition()
def t_partition():
    arr = [
        logic.Product(1, "A", "T", 3000, 1, ""),
        logic.Product(2, "B", "T", 500, 1, ""),
        logic.Product(3, "C", "T", 1500, 1, ""),
    ]
    idx = logic.partition(arr, 0, 2)
    assert idx == 1 and arr[idx].price == 1500.0 and arr[0].price == 500.0 and arr[2].price == 3000.0

# 11. quick_sort()
def t_quick_sort():
    arr = [
        logic.Product(1, "A", "T", 4500, 1, ""),
        logic.Product(2, "B", "T", 999, 1, ""),
        logic.Product(3, "C", "T", 3999, 1, ""),
        logic.Product(4, "D", "T", 2499, 1, ""),
    ]
    logic.quick_sort(arr, 0, len(arr) - 1)
    assert [p.price for p in arr] == [999.0, 2499.0, 3999.0, 4500.0]

# 12. Cart (qty, add, stock limit, undo, redo, total_price, clear)
def t_cart():
    p = logic.Product(101, "Watch", "Wearable", 1000, 2, "")
    c = logic.Cart()
    c.add(p)
    c.add(p)
    assert c.qty(p) == 2 and c.total_price() == 2000.0
    try:
        c.add(p)
        raise AssertionError("Stock limit par Cart.add ne OutOfStockError raise nahi kiya")
    except logic.OutOfStockError:
        pass
    c.undo()
    assert c.qty(p) == 1
    c.redo()
    assert c.qty(p) == 2
    c.clear()
    assert len(c.items) == 0 and len(c.undone) == 0

# 13. validate_customer()
def t_validate():
    assert logic.validate_customer("", "a@b.com", "9876543210")[0] is False
    assert logic.validate_customer("Ananya", "wrong_email", "9876543210")[0] is False
    assert logic.validate_customer("Ananya", "a@b.com", "12345")[0] is False
    assert logic.validate_customer("Ananya", "a@b.com", "9876543210")[0] is True

# 14. place_order() & load_orders()
def t_place_order():
    if os.path.exists("orders.csv"): os.remove("orders.csv")
    items = [logic.Product(101, "Watch", "Wearable", 1000, 3, "Nice")]
    c = logic.Cart()
    c.add(items[0])
    c.add(items[0])
    o = logic.place_order("Ananya", "a@b.com", "9876543210", "Cash on Delivery", c, items)
    assert o["order_id"].startswith("ORD-")
    assert o["total"] == 2000.0 and o["items"] == "Watch x2" and o["payment"] == "Cash on Delivery"
    assert items[0].get_stock() == 1 and len(c.items) == 0 and os.path.exists("orders.csv")

def t_load_orders():
    with open("orders.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ORD-1111", "01-Jan-2026 10:00 AM", "Old", "o@b.com", "9876543210", "Watch x1", "1000"])
        w.writerow(["ORD-2222", "02-Jan-2026 11:00 AM", "New", "n@b.com", "9876543210", "Card / UPI (Demo)", "Watch x2", "2000"])
    orders = logic.load_orders()
    assert len(orders) == 2
    assert orders[0]["order_id"] == "ORD-2222"          # newest upar
    assert orders[1]["payment"] == "Cash on Delivery"   # purani 7-col CSV safe

# print("\n====== NEXNOVA STORE_LOGIC CHECKER ======")
# run_test("1.  ADMIN_PASSWORD", t_admin)
# run_test("2.  OutOfStockError", t_error)
# run_test("3.  Product class", t_product)
# run_test("4.  save_products()", t_save_products)
# run_test("5.  load_products()", t_load_products)
# run_test("6.  save_image()", t_save_image)
# run_test("7.  linear_search()", t_linear_search)
# run_test("8.  binary_search()", t_binary_search)
# run_test("9.  delete_product()", t_delete_product)
# run_test("10. partition()", t_partition)
# run_test("11. quick_sort()", t_quick_sort)
# run_test("12. Cart class (Undo/Redo)", t_cart)
# run_test("13. validate_customer()", t_validate)
# run_test("14. place_order()", t_place_order)
# run_test("15. load_orders()", t_load_orders)
# print(f"=========================================\nSCORE: {passed} / {total} PASSED\n")

clean()
