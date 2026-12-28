# store_logic.py = dukaan ka DIMAAG (sirf Python + DSA, koi UI nahi)
import csv
import random
import re
from datetime import datetime

ADMIN_PASSWORD = "nex123"                   # admin ka password (apna set karo)

class OutOfStockError(Exception): pass      # Day 30: apna error

class Product:                              # Day 19-23: OOP
    def __init__(self, pid, name, tag, price, stock, about, image=""):
        self.pid = int(pid)
        self.name = name
        self.tag = tag
        self.price = float(price)
        self.__stock = int(stock)           # private: bahar se seedha change nahi hoga
        self.about = about
        self.image = image                  # photo ki file ka naam ("" = photo nahi)

    def get_stock(self):
        return self.__stock

    def set_stock(self, qty):               # admin stock badal sake (private ko function se badlo)
        self.__stock = int(qty)

    def reduce_stock(self, qty):
        if qty > self.__stock:
            raise OutOfStockError(f"Only {self.__stock} left for {self.name}!")
        self.__stock -= qty

def save_products(products):                # Day 16-18: file handling
    with open("products.csv", "w", newline="") as f:
        for p in products:
            csv.writer(f).writerow([p.pid, p.name, p.tag, p.price, p.get_stock(), p.about, p.image])

def load_products():
    products = []
    try:
        with open("products.csv", "r") as f:
            for r in csv.reader(f):
                if len(r) == 6: r.append("")       # purani file mein photo ka column nahi tha
                products.append(Product(r[0], r[1], r[2], r[3], r[4], r[5], r[6]))
    except FileNotFoundError:
        products.append(Product(101, "Studio Headphones", "Audio", 2499, 5, "Wireless noise-canceling headphones"))
        products.append(Product(102, "Pulse Watch", "Wearable", 3999, 4, "AMOLED fitness tracking smartwatch"))
        products.append(Product(103, "KeyPro 65", "Tech", 4500, 3, "Compact tactile mechanical keyboard"))
        save_products(products)
    return products

def save_image(photo, pid):                 # photo ko file mein likho (wb = bytes likhna)
    path = f"product_{pid}.png"
    with open(path, "wb") as f:
        f.write(photo.getbuffer())
    return path

def delete_product(products, pid):          # product hatao + CSV update
    products.remove(binary_search(products, pid))
    save_products(products)

def linear_search(products, word):          # Day 25: har product check karo
    return [p for p in products if word.lower() in p.name.lower() or word.lower() in p.tag.lower()]   # Day 10: comprehension

def binary_search(products, target_id):     # list pid se sorted honi chahiye
    low, high = 0, len(products) - 1
    while low <= high:
        mid = (low + high) // 2
        if products[mid].pid == target_id:
            return products[mid]
        elif products[mid].pid < target_id:
            low = mid + 1
        else:
            high = mid - 1
    return None

def partition(arr, low, high):              # Day 31: quick sort (price ke hisaab se)
    pivot = arr[high].price
    i = low - 1
    for j in range(low, high):
        if arr[j].price <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1

def quick_sort(arr, low, high):
    if low < high:
        p = partition(arr, low, high)
        quick_sort(arr, low, p - 1)
        quick_sort(arr, p + 1, high)

class Cart:                                 # Day 17, 22: undo/redo = stack
    def __init__(self):
        self.items = []                     # har "Add" par product yahan judta hai
        self.undone = []                    # undo kiye hue products (redo ke liye)

    def qty(self, product):
        return self.items.count(product)

    def add(self, product):
        if self.qty(product) + 1 > product.get_stock():
            raise OutOfStockError(f"Stock limit reached! Only {product.get_stock()} available.")
        self.items.append(product)
        self.undone = []

    def undo(self):
        if self.items:
            self.undone.append(self.items.pop())

    def redo(self):
        if self.undone:
            self.items.append(self.undone.pop())

    def total_price(self):
        total = 0
        for p in self.items:
            total += p.price
        return total

    def clear(self):
        self.items = []
        self.undone = []

def validate_customer(name, email, phone):  # Day 28: regex
    if name.strip() == "": return False, "Please enter your name."
    if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email.strip()): return False, "Please enter a valid email address."
    if not re.match(r"^[0-9]{10}$", phone.strip()): return False, "Phone number must be exactly 10 digits."
    return True, "Valid"

def place_order(name, email, phone, payment, cart, products):
    names = []
    for p in products:                      # jitna cart mein hai utna stock kam karo
        if cart.qty(p) > 0:
            p.reduce_stock(cart.qty(p))
            names.append(f"{p.name} x{cart.qty(p)}")
    order = {"order_id": "ORD-" + str(random.randint(1000, 9999)),     # Day 27: random
             "date": datetime.now().strftime("%d-%b-%Y %I:%M %p"),     # Day 25: datetime
             "name": name, "email": email, "phone": phone, "payment": payment,
             "items": ", ".join(names), "total": cart.total_price()}
    save_products(products)
    with open("orders.csv", "a", newline="") as f:
        csv.writer(f).writerow(list(order.values()))
    cart.clear()
    return order

def load_orders():
    orders = []
    try:
        with open("orders.csv", "r") as f:
            for r in csv.reader(f):
                if len(r) == 7: r.insert(5, "Cash on Delivery")   # purani file mein payment ka column nahi tha
                orders.append({"order_id": r[0], "date": r[1], "name": r[2], "email": r[3],
                               "phone": r[4], "payment": r[5], "items": r[6], "total": r[7]})
    except FileNotFoundError:
        pass
    return orders[::-1]                     # naya order sabse upar
