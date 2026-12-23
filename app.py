# app.py = SCREEN. Button dabao -> store_logic ka function chalega -> page badal jayega.
import streamlit as st
import store_logic as logic
import theme

st.set_page_config(page_title="NexNova", page_icon="🛍️", layout="wide")
st.markdown(theme.load_css(), unsafe_allow_html=True)

# session_state = app ki memory (page refresh hone par bhi yaad rehta hai)
if "page" not in st.session_state:
    st.session_state.page = "shop"
    st.session_state.products = logic.load_products()
    st.session_state.cart = logic.Cart()
    st.session_state.last_order = None
products = st.session_state.products
cart = st.session_state.cart

def go_to(page):
    st.session_state.page = page
    st.session_state.last_order = None
    st.rerun()

def add_to_cart(product):
    try:
        cart.add(product)
        st.rerun()
    except logic.OutOfStockError as e:
        st.error(str(e))

# ---------- TOP NAVBAR (har page par) ----------
cols = st.columns([3.5, 1, 1.1, 1.1, 1])
cols[0].markdown('<div class="brand-logo">NEX<span>NOVA</span></div>', unsafe_allow_html=True)
labels = ["Shop", f"Cart ({len(cart.items)})", "Checkout", "Orders"]
pages = ["shop", "cart", "checkout", "orders"]
for i in range(4):
    kind = "secondary"
    if st.session_state.page == pages[i]: kind = "primary"
    if cols[i + 1].button(labels[i], use_container_width=True, type=kind): go_to(pages[i])
st.divider()

# ---------- PAGE 1: SHOP ----------
if st.session_state.page == "shop":
    c1, c2, c3 = st.columns([2.2, 1.2, 1.4])
    search = c1.text_input("Search", placeholder="Search product name or tag...", label_visibility="collapsed")
    find_id = c2.text_input("Find ID", placeholder="Find by ID (e.g. 101)", label_visibility="collapsed")
    sort_by = c3.selectbox("Sort", ["Sort: Default (ID)", "Price: Low to High", "Price: High to Low"], label_visibility="collapsed")
    items = list(products)
    if find_id.strip().isdigit():                                  # Binary Search
        found = logic.binary_search(products, int(find_id))
        items = []
        if found: items.append(found)
    elif search.strip() != "":                                     # Linear Search
        items = logic.linear_search(products, search)
    if sort_by != "Sort: Default (ID)" and len(items) > 1:         # Quick Sort
        logic.quick_sort(items, 0, len(items) - 1)
        if sort_by == "Price: High to Low": items = items[::-1]
    cards = items + ["ADD"]                                        # aakhri card = Add Product
    for start in range(0, len(cards), 4):
        row = st.columns(4)
        chunk = cards[start:start + 4]
        for j in range(len(chunk)):
            with row[j]:
                if chunk[j] == "ADD":
                    st.markdown(theme.add_card_html(), unsafe_allow_html=True)
                    if st.button("+ Add Product", key="open_add", use_container_width=True): go_to("add_product")
                else:
                    st.markdown(theme.product_card_html(chunk[j]), unsafe_allow_html=True)
                    if st.button("Add to Cart", key=f"add_{chunk[j].pid}", use_container_width=True, type="primary"): add_to_cart(chunk[j])

# ---------- PAGE 2: ADD PRODUCT ----------
elif st.session_state.page == "add_product":
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        st.subheader("Add New Product")
        photo_mode = st.radio("Product Photo", ["Upload Photo", "Take Picture (Camera)"], horizontal=True)
        if photo_mode == "Upload Photo":
            photo = st.file_uploader("Upload from File Explorer (JPG, PNG)", type=["jpg", "jpeg", "png"])
        else:
            photo = st.camera_input("Click Product Picture")

        name = st.text_input("Product Name", placeholder="e.g. Minimal Desk Lamp")
        a, b, c = st.columns(3)
        tag = a.selectbox("Tag / Category", ["Tech", "Audio", "Wearable", "Fashion", "Lifestyle"])
        price = b.number_input("Price (₹)", min_value=1, value=999, step=50)
        stock = c.number_input("Stock", min_value=1, value=5, step=1)
        about = st.text_area("About Product", placeholder="Short 1-line description...", height=80)
        if st.button("Save Product", type="primary", use_container_width=True):
            if name.strip() == "":
                st.error("Product name is required!")
            else:
                new_id = products[-1].pid + 1 if products else 101
                img_path = logic.save_image(photo, new_id)
                products.append(logic.Product(new_id, name.strip(), tag, price, stock, about.strip(), img_path))
                logic.save_products(products)
                go_to("shop")
        if st.button("← Back", use_container_width=True): go_to("shop")

# ---------- PAGE 3: CART ----------
elif st.session_state.page == "cart":
    st.subheader("Your Shopping Cart")
    if len(cart.items) == 0: st.info("Your cart is empty.")
    for p in products:
        qty = cart.qty(p)
        if qty > 0:
            n_col, p_col, q_col, s_col = st.columns([3, 1.2, 1.5, 1.3])
            n_col.markdown(f"**{p.name}**  \n<span class='muted'>#{p.pid} • {p.tag}</span>", unsafe_allow_html=True)
            p_col.markdown(f"₹{int(p.price):,}")
            minus, number, plus = q_col.columns(3)
            if minus.button("−", key=f"dec_{p.pid}"):
                cart.items.remove(p)
                st.rerun()
            number.markdown(f"<div style='text-align:center; padding-top:6px;'><b>{qty}</b></div>", unsafe_allow_html=True)
            if plus.button("+", key=f"inc_{p.pid}"): add_to_cart(p)
            s_col.markdown(f"**₹{int(p.price * qty):,}**")
            st.divider()
    if len(cart.items) > 0:
        u1, u2, u3, u4 = st.columns([1, 1, 1, 2])
        if u1.button("↩ Undo", use_container_width=True):
            cart.undo()
            st.rerun()
        if u2.button("↪ Redo", use_container_width=True):
            cart.redo()
            st.rerun()
        if u3.button("Clear", use_container_width=True):
            cart.clear()
            st.rerun()
        u4.markdown(f"### Total: ₹{int(cart.total_price()):,}")
        if u4.button("Proceed to Checkout →", type="primary", use_container_width=True): go_to("checkout")

# ---------- PAGE 4: CHECKOUT ----------
elif st.session_state.page == "checkout":
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        if st.session_state.last_order:
            st.markdown(theme.invoice_html(st.session_state.last_order), unsafe_allow_html=True)
            if st.button("Continue Shopping", type="primary", use_container_width=True): go_to("shop")
        elif len(cart.items) == 0: st.info("Add items to your cart before checking out.")
        else:
            st.subheader("Checkout")
            st.markdown(f"**Payable Amount: ₹{int(cart.total_price()):,}**")
            name = st.text_input("Full Name", placeholder="e.g. Ananya Sharma")
            email = st.text_input("Email Address", placeholder="ananya@example.com")
            phone = st.text_input("Phone Number (10 digits)", placeholder="9876543210")
            payment = st.radio("Payment Method", ["Cash on Delivery", "Card / UPI (Demo)"], horizontal=True)
            if st.button("Place Order", type="primary", use_container_width=True):
                ok, message = logic.validate_customer(name, email, phone)
                if not ok:
                    st.error(message)
                else:
                    try:
                        st.session_state.last_order = logic.place_order(name.strip(), email.strip(), phone.strip(), payment, cart, products)
                        st.rerun()
                    except logic.OutOfStockError as e:
                        st.error(str(e))

# ---------- PAGE 5: ORDERS ----------
elif st.session_state.page == "orders":
    st.subheader("Order History")
    orders = logic.load_orders()
    if len(orders) == 0: st.info("No orders placed yet.")
    for o in orders:
        st.markdown(theme.order_card_html(o), unsafe_allow_html=True)
