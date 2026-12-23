# theme.py = sirf LOOK (HTML + CSS). Isme Python logic nahi hai.
import base64
import os

ICONS = {"Audio": "🎧", "Wearable": "⌚", "Tech": "⌨️", "Fashion": "👕", "Lifestyle": "💡"}

def load_css():
    return """
    <style>
    .stApp { background: #0D0E12; color: #F3F4F6; }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 1.5rem; max-width: 1200px; }
    .brand-logo { font-size: 1.6rem; font-weight: 800; letter-spacing: 2px; color: #FFFFFF; }
    .brand-logo span { color: #818CF8; }
    .card { background: #16181F; border: 1px solid #262936; border-radius: 14px; margin-bottom: 10px; overflow: hidden; }
    .box { padding: 20px; }
    .green { border-left: 4px solid #10B981; }
    .prod-img { width: 100%; height: 185px; object-fit: cover; display: block; background: #1A1C24; }
    .icon { height: 185px; font-size: 64px; background: #1A1C24; filter: grayscale(1); opacity: 0.5; display: flex; align-items: center; justify-content: center; }
    .body { padding: 14px; }
    .pill { background: #232738; color: #A5B4FC; font-size: 0.72rem; padding: 3px 10px; border-radius: 999px; }
    .title { font-size: 1.05rem; font-weight: 700; color: #FFFFFF; margin: 8px 0 4px; }
    .about { font-size: 0.82rem; color: #9CA3AF; height: 38px; overflow: hidden; }
    .row { display: flex; justify-content: space-between; align-items: center; }
    .price { font-size: 1.15rem; font-weight: 700; color: #FFFFFF; }
    .muted { color: #9CA3AF; font-size: 0.85rem; }
    .add-card { background: #13151B; border: 2px dashed #2E3240; border-radius: 14px; height: 325px; margin-bottom: 10px; text-align: center; display: flex; flex-direction: column; align-items: center; justify-content: center; }
    div.stButton > button { border-radius: 10px; font-weight: 600; border: 1px solid #2E3240; background: #1B1E28; color: #F9FAFB; }
    div.stButton > button:hover { background: #FFFFFF; color: #0D0E12; }
    div.stButton > button[kind="primary"] { background: #FFFFFF; color: #0D0E12; border: none; }
    </style>
    """

def product_card_html(p):
    if p.image and os.path.exists(p.image):
        with open(p.image, "rb") as f:
            img_data = base64.b64encode(f.read()).decode()
        top = f'<img src="data:image/png;base64,{img_data}" class="prod-img">'
    else:
        top = f'<div class="icon">{ICONS.get(p.tag, "⌨️")}</div>'

    return f"""
    <div class="card">{top}
        <div class="body"><span class="pill">{p.tag} • #{p.pid}</span>
            <div class="title">{p.name}</div>
            <div class="about">{p.about}</div>
            <div class="row"><span class="price">₹{int(p.price):,}</span><span class="muted">Stock: {p.get_stock()}</span></div>
        </div>
    </div>"""

def add_card_html():
    return '<div class="add-card"><h1 class="muted">+</h1><b>Add New Product</b><span class="muted">List a new item in your store</span></div>'

def invoice_html(o):
    return f"""
    <div class="card box green">
        <h3 style="color:#10B981;">Order Confirmed — {o['order_id']}</h3>
        <p class="muted">Date: {o['date']} • Payment: {o['payment']}</p>
        <p><b>Customer:</b> {o['name']} ({o['email']} | {o['phone']})</p>
        <p><b>Items:</b> {o['items']}</p>
        <h3>Total Paid: ₹{int(float(o['total'])):,}</h3>
    </div>"""

def order_card_html(o):
    return f"""
    <div class="card box">
        <div class="row"><b>{o['order_id']} — {o['name']}</b><b style="color:#A5B4FC;">₹{int(float(o['total'])):,}</b></div>
        <div class="muted" style="margin:6px 0;">{o['date']} • {o['payment']} • {o['email']} • {o['phone']}</div>
        <div>Items: {o['items']}</div>
    </div>"""
