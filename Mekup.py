import webbrowser
from urllib.parse import quote_plus

import requests
import streamlit as st

API_URL = "https://dummyjson.com/products/category/beauty"

st.set_page_config(page_title="Online Makeup Products Store", page_icon="💄", layout="wide")
hide_github_icon = """
    <style>
    /* ઉપરનો આખો ટૂલબાર (GitHub આઇકોન, Share, Star, 3-dots) છુપાવવા માટે */
    [data-testid="stToolbar"] {
        visibility: hidden;
        display: none;
    }
    /* નીચેનું 'Hosted with Streamlit' ફૂટર છુપાવવા માટે */
    footer {
        visibility: hidden;
        display: none;
    }
    </style>
"""
st.markdown(hide_github_icon, unsafe_allow_html=True)


@st.cache_data(ttl=600)
def fetch_products():
    """Fetch makeup (beauty) products from the DummyJSON REST API."""
    response = requests.get(API_URL, timeout=10)
    response.raise_for_status()
    return response.json().get("products", [])


def amazon_url(title):
    return f"https://www.amazon.in/s?k={quote_plus(title)}"


st.title("💄 Online Makeup Products Store")
st.caption("Built with Python & Streamlit | Data from DummyJSON API")

query = st.text_input("🔍 Search products", placeholder="e.g. mascara, lipstick, nail polish")

try:
    products = fetch_products()
except requests.exceptions.RequestException as e:
    st.error(f"Could not load products. Check your internet connection.\n\n{e}")
    st.stop()

if query:
    q = query.lower()
    products = [
        p for p in products
        if q in p["title"].lower() or q in p.get("description", "").lower()
    ]

if not products:
    st.warning("No products found. Try a different keyword.")
    st.stop()

st.write(f"Showing **{len(products)}** product(s)")

COLUMNS = 3
for start in range(0, len(products), COLUMNS):
    cols = st.columns(COLUMNS)
    for col, product in zip(cols, products[start:start + COLUMNS]):
        with col:
            with st.container(border=True):
                image = product.get("thumbnail") or (product.get("images") or [None])[0]
                if image:
                    st.image(image, use_container_width=True)
                st.subheader(product["title"])
                st.write(product.get("description", ""))
                st.write(f"⭐ {product.get('rating', 'N/A')}   |   💲 **{product['price']}**")
                st.link_button("🛒 Buy Now", amazon_url(product["title"]), use_container_width=True)
