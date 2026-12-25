# app.py = SCREEN. Button dabao -> store_logic ka function chalega -> page badal jayega.
import streamlit as st
import store_logic as logic
import theme
import ui

st.set_page_config(page_title="NexNova", page_icon="🛍️", layout="wide")
st.markdown(theme.load_css(), unsafe_allow_html=True)

# session_state = app ki memory (page refresh hone par bhi yaad rehta hai)
if "page" not in st.session_state:
    st.session_state.page = "shop"
    st.session_state.products = logic.load_products()
    st.session_state.cart = logic.Cart()
    st.session_state.last_order = None
    st.session_state.is_admin = False       # admin login hua ya nahi
    st.session_state.edit_pid = 0           # kis product ko edit karna hai (0 = naya)
products = st.session_state.products
cart = st.session_state.cart
page = st.session_state.page

# ---------- TOP NAVBAR (har page par) ----------
cols = st.columns([3.0, 0.9, 1.1, 1.0, 0.9, 1.1])
cols[0].markdown('<div class="brand-logo">NEX<span>NOVA</span></div>', unsafe_allow_html=True)
labels = ["Shop", f"Cart ({len(cart.items)})", "Checkout", "Orders", "🔒 Admin"]
pages = ["shop", "cart", "checkout", "orders", "admin"]
if st.session_state.is_admin:
    labels[4] = "🔓 Logout"
    pages[4] = "logout"
for i in range(5):
    kind = "secondary"
    if page == pages[i]: kind = "primary"
    if cols[i + 1].button(labels[i], use_container_width=True, type=kind): ui.go_to(pages[i])
st.divider()

# ---------- PAGE 1: SHOP ----------
if page == "shop":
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
    cards = items
    if st.session_state.is_admin: cards = items + ["ADD"]          # "+ Add" card sirf admin ko
    for i in range(len(cards)):
        if i % 4 == 0: row = st.columns(4)                         # har 4 card ke baad nayi row
        with row[i % 4]:
            p = cards[i]
            if p == "ADD":
                st.markdown(theme.add_card_html(), unsafe_allow_html=True)
                if st.button("+ Add Product", key="open_add", use_container_width=True): ui.go_to("product_form")
                continue
            if p.image != "": st.image(p.image)
            st.markdown(theme.product_card_html(p), unsafe_allow_html=True)
            if st.button("Add to Cart", key=f"add_{p.pid}", use_container_width=True, type="primary"): ui.add_to_cart(p)
            if st.session_state.is_admin:                          # admin ke buttons
                b1, b2 = st.columns(2)
                if b1.button("✏️ Edit", key=f"edit_{p.pid}", use_container_width=True): ui.go_to("product_form", p.pid)
                if b2.button("🗑️ Del", key=f"del_{p.pid}", use_container_width=True):
                    logic.delete_product(products, p.pid)
                    cart.clear()
                    st.rerun()

# ---------- ADMIN PAGES (ui.py mein hain) ----------
elif page == "admin": ui.login_page()
elif page == "product_form" and st.session_state.is_admin: ui.product_form_page()

# ---------- PAGE 5: CART ----------
elif page == "cart":
    st.subheader("Your Shopping Cart")
    if len(cart.items) == 0: st.info("Your cart is empty.")
    for p in products:
        qty = cart.qty(p)
        if qty > 0:
            n_col, p_col, q_col, s_col = st.columns([3, 1.2, 1.5, 1.3])
            n_col.write(f"**{p.name}**")
            n_col.caption(f"#{p.pid} • {p.tag}")
            p_col.write(f"₹{int(p.price):,}")
            minus, number, plus = q_col.columns(3)
            if minus.button("−", key=f"dec_{p.pid}"):
                cart.items.remove(p)
                st.rerun()
            number.write(f"**{qty}**")
            if plus.button("+", key=f"inc_{p.pid}"): ui.add_to_cart(p)
            s_col.write(f"**₹{int(p.price * qty):,}**")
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
        if u4.button("Proceed to Checkout →", type="primary", use_container_width=True): ui.go_to("checkout")

# ---------- PAGE 6: CHECKOUT ----------
elif page == "checkout":
    with st.columns([1, 2, 1])[1]:
        if st.session_state.last_order:
            ui.show_order(st.session_state.last_order)
            if st.button("Continue Shopping", type="primary", use_container_width=True): ui.go_to("shop")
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

# ---------- PAGE 7: ORDERS ----------
elif page == "orders":
    st.subheader("Order History")
    orders = logic.load_orders()
    if len(orders) == 0: st.info("No orders placed yet.")
    for o in orders:
        ui.show_order(o)

