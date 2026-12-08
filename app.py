import streamlit as st
from modules.crm_module import render_crm
from modules.data_sql_module import render_data_sql
from modules.ecommerce_module import render_ecommerce

st.set_page_config(
    page_title="BizPulse AI - Enterprise Suite",
    page_icon="⚡",
    layout="wide"
)

st.sidebar.title("⚡ BizPulse AI")
st.sidebar.markdown("Plateforme Intelligente de Gestion & Data")

menu = st.sidebar.radio(
    "Navigation",
    ["1. Smart CRM & IA", "2. Data Cleaner & SQL", "3. E-Commerce Hub"]
)

if menu == "1. Smart CRM & IA":
    render_crm()
elif menu == "2. Data Cleaner & SQL":
    render_data_sql()
elif menu == "3. E-Commerce Hub":
    render_ecommerce()
