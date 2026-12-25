# ui.py = chhote helper + admin ke 3 page (taaki app.py chhota rahe). Yeh bhi apna module hai (Day 24).
import streamlit as st
import store_logic as logic

def go_to(page, pid=0):
    if page == "logout":
        st.session_state.is_admin = False
        page = "shop"
    st.session_state.edit_pid = pid
    st.session_state.page = page
    st.session_state.last_order = None
    st.rerun()

def add_to_cart(product):
    try:
        st.session_state.cart.add(product)
        st.rerun()
    except logic.OutOfStockError as e:
        st.error(str(e))

def pick_photo():                           # Upload ya Camera (2 pages mein kaam aata hai)
    mode = st.radio("Product Photo", ["Upload Photo", "Take Picture (Camera)"], horizontal=True)
    if mode == "Upload Photo":
        return st.file_uploader("Upload JPG or PNG", type=["jpg", "jpeg", "png"])
    return st.camera_input("Click Picture")

def show_order(o):                          # invoice + orders page dono yahi use karte hain (sirf Python)
    with st.container(border=True):
        st.subheader(f"{o['order_id']}  •  ₹{int(float(o['total'])):,}")
        st.caption(f"{o['date']}  •  {o['payment']}")
        st.write(f"**Customer:** {o['name']}  ({o['email']} | {o['phone']})")
        st.write(f"**Items:** {o['items']}")

def login_page():
    with st.columns([1.3, 1.4, 1.3])[1]:
        st.subheader("🔒 Admin Login")
        pwd = st.text_input("Admin Password", type="password", placeholder="Enter store password")
        if st.button("Login", type="primary", use_container_width=True):
            if pwd == logic.ADMIN_PASSWORD:
                st.session_state.is_admin = True
                go_to("shop")
            else:
                st.error("Wrong password! Access denied.")

TAGS = ["Tech", "Audio", "Wearable", "Fashion", "Lifestyle"]

def product_form_page():                    # ek hi page: naya product ADD bhi, purana EDIT bhi
    products = st.session_state.products
    old = logic.binary_search(products, st.session_state.edit_pid)    # edit_pid 0 hai toh None (naya product)
    name, tag, price, stock, about = "", "Tech", 999, 5, ""
    if old:
        name, tag, price, stock, about = old.name, old.tag, int(old.price), old.get_stock(), old.about
    with st.columns([1, 2, 1])[1]:
        if old: st.subheader(f"Edit Product #{old.pid}")
        else: st.subheader("Add New Product")
        photo = pick_photo()
        name = st.text_input("Product Name", value=name)
        a, b, c = st.columns(3)
        tag = a.selectbox("Tag / Category", TAGS, index=TAGS.index(tag))
        price = b.number_input("Price (₹)", min_value=1, value=price, step=50)
        stock = c.number_input("Stock", min_value=0, value=stock, step=1)
        about = st.text_area("About Product", value=about, height=80)
        if st.button("Save Product", type="primary", use_container_width=True):
            if name.strip() == "":
                st.error("Product name is required!")
            else:
                if old is None:             # naya product: nayi id + list mein jodo
                    new_id = 101
                    if len(products) > 0: new_id = products[-1].pid + 1
                    old = logic.Product(new_id, name, tag, price, stock, about)
                    products.append(old)
                old.name, old.tag, old.price, old.about = name.strip(), tag, float(price), about.strip()
                old.set_stock(stock)
                if photo: old.image = logic.save_image(photo, old.pid)
                logic.save_products(products)
                go_to("shop")
        if st.button("← Back", use_container_width=True): go_to("shop")
