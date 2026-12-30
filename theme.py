ICONS = {"Audio": "🎧", "Wearable": "⌚", "Tech": "⌨️", "Fashion": "👕", "Lifestyle": "💡"}

def load_css():
    return """
    <style>
    .stApp { background: #0D0E12; color: #F3F4F6; }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 1.5rem; max-width: 1200px; }
    .brand-logo { font-size: 1.6rem; font-weight: 800; letter-spacing: 2px; color: #FFFFFF; } .brand-logo span { color: #818CF8; }
    .card { background: #16181F; border: 1px solid #262936; border-radius: 14px; margin-bottom: 10px; overflow: hidden; }
    .flat { border-radius: 0 0 14px 14px; margin-top: -1rem; border-top: none; }
    [data-testid="stImage"] img { height: 185px; object-fit: cover; border-radius: 14px 14px 0 0; }
    [data-testid="stVerticalBlockBorderWrapper"] { background: #16181F; border-color: #262936; border-radius: 14px; }
    .icon { height: 185px; font-size: 64px; background: #1A1C24; filter: grayscale(1); opacity: 0.7; display: flex; align-items: center; justify-content: center; }
    .body { padding: 14px; } .pill { background: #232738; color: #A5B4FC; font-size: 0.72rem; padding: 3px 10px; border-radius: 999px; }
    .title { font-size: 1.05rem; font-weight: 700; color: #FFFFFF; margin: 8px 0 4px; } .about { font-size: 0.82rem; color: #9CA3AF; height: 38px; overflow: hidden; }
    .row { display: flex; justify-content: space-between; align-items: center; } .price { font-size: 1.15rem; font-weight: 700; color: #FFFFFF; } .muted { color: #9CA3AF; font-size: 0.85rem; }
    .add-card { background: #13151B; border: 2px dashed #2E3240; border-radius: 14px; height: 325px; margin-bottom: 10px; text-align: center; display: flex; flex-direction: column; align-items: center; justify-content: center; }
    div.stButton > button { border-radius: 10px; font-weight: 600; border: 1px solid #2E3240; background: #1B1E28; color: #F9FAFB; }
    div.stButton > button:hover { background: #FFFFFF; color: #0D0E12; }
    div.stButton > button[kind="primary"] { background: #FFFFFF; color: #0D0E12; border: none; }
    @media (max-width: 640px) {
        [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 12px 5px !important; }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 0 !important; width: auto !important; flex: 1 1 0 !important; }
        [data-testid="stColumn"]:has([data-testid="stVerticalBlock"]:empty) { display: none !important; }
        [data-testid="stHorizontalBlock"]:has(.brand-logo) > [data-testid="stColumn"] { flex: 1 1 auto !important; }
        [data-testid="stHorizontalBlock"]:has(.brand-logo) > [data-testid="stColumn"]:first-child { flex: 1 1 100% !important; }
        [data-testid="stMarkdown"]:has(.brand-logo) div { width: 100%; text-align: center; }
        [data-testid="stHorizontalBlock"]:has(.card, .add-card) > [data-testid="stColumn"] { flex: 0 0 calc(50% - 4px) !important; max-width: calc(50% - 4px) !important; }
        div.stButton > button { font-size: 0.68rem !important; padding: 3px 6px !important; min-height: 32px !important; white-space: nowrap !important; }
        hr { margin: 10px 0 !important; }
    }

    </style>"""

def product_card_html(p):            
    top = f'<div class="icon">{ICONS.get(p.tag, "📦")}</div>'
    style = "card"
    if p.image != "":
        top = ""
        style = "card flat"
    return f"""
    <div class="{style}">{top}<div class="body"><span class="pill">{p.tag} • #{p.pid}</span>
        <div class="title">{p.name}</div><div class="about">{p.about}</div>
        <div class="row"><span class="price">₹{int(p.price):,}</span><span class="muted">Stock: {p.get_stock()}</span></div>
    </div></div>"""

def add_card_html():
    return '<div class="add-card"><h1 class="muted">+</h1><b>Add New Product</b><span class="muted">List a new item in your store</span></div>'
