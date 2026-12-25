import streamlit as st
import store_logic as logic
import theme
import ui

st.set_page_config(page_title="NexNova", page_icon="🛍️", layout="wide")
st.markdown(theme.load_css(), unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "shop"
    st.session_state.products = logic.load_products()
    st.session_state.cart = logic.Cart()
    st.session_state.last_order = None
    st.session_state.is_admin = False
    st.session_state.edit_pid = 0
products = st.session_state.products
cart = st.session_state.cart
page = st.session_state.page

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

if page == "shop":
    c1, c2, c3 = st.columns([2.2, 1.2, 1.4])
    search = c1.text_input("Search", placeholder="Search product name or tag...", label_visibility="collapsed")
    find_id = c2.text_input("Find ID", placeholder="Find by ID (e.g. 101)", label_visibility="collapsed")
    sort_by = c3.selectbox("Sort", ["Sort: Default (ID)", "Price: Low to High", "Price: High to Low"], label_visibility="collapsed")
    items = list(products)
    if find_id.strip().isdigit():
        found = logic.binary_search(products, int(find_id))
        items = []
        if found: items.append(found)
    elif search.strip() != "":
        items = logic.linear_search(products, search)
    if sort_by != "Sort: Default (ID)" and len(items) > 1:
        logic.quick_sort(items, 0, len(items) - 1)
        if sort_by == "Price: High to Low": items = items[::-1]
    cards = items
    if st.session_state.is_admin: cards = items + ["ADD"]
    for i in range(len(cards)):
        if i % 4 == 0: row = st.columns(4)
        with row[i % 4]:
            p = cards[i]
            if p == "ADD":
                st.markdown(theme.add_card)
