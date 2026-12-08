import streamlit as st
from modules.crm_module import render_crm

st.set_page_config(
    page_title="BizPulse AI - Enterprise Suite",
    page_icon="⚡",
    layout="wide"
)

st.sidebar.title("⚡ BizPulse AI")
st.sidebar.markdown("Plateforme Intelligente de Gestion & Data")

menu = st.sidebar.radio("Navigation", ["1. Smart CRM & IA", "2. Data Cleaner & SQL (Bientôt)", "3. E-Commerce Hub (Bientôt)"])

if menu == "1. Smart CRM & IA":
    render_crm()
elif menu == "2. Data Cleaner & SQL (Bientôt)":
    st.title("📊 Smart Data & SQL Assistant")
    st.info("Module 2 en cours de chargement...")
elif menu == "3. E-Commerce Hub (Bientôt)":
    st.title("🛒 E-Commerce Catalog & Pricing")
    st.info("Module 3 en cours de chargement...")
