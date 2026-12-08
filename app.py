import streamlit as st
from modules.crm_module import render_crm
from modules.data_sql_module import render_data_sql
from modules.ecommerce_module import render_ecommerce

st.set_page_config(
    page_title="BizPulse AI — Enterprise Suite",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if "active_module" not in st.session_state:
    st.session_state.active_module = "crm"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #0f172a;
}

.stApp {
    background: linear-gradient(180deg, #ffffff 0%, #f8fafc 45%, #f1f5f9 100%);
    color: #0f172a;
}

@keyframes softRise {
    0% { opacity: 0; transform: translateY(8px); }
    100% { opacity: 1; transform: translateY(0); }
}

@keyframes subtleFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-4px); }
}

.block-container {
    animation: softRise 0.35s ease-out;
    max-width: 1240px;
    padding-top: 1.2rem !important;
    padding-bottom: 3rem !important;
}

.top-announce {
    background: #0f172a;
    color: #ffffff;
    font-size: 13px;
    font-weight: 500;
    padding: 9px 18px;
    border-radius: 12px;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.12);
}

.tn-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.22);
    padding: 3px 10px;
    border-radius: 7px;
    font-weight: 700;
    font-size: 12px;
    color: #ffffff;
}

.saas-hero {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 20px;
    padding: 26px 30px;
    margin-bottom: 20px;
    box-shadow: 0 10px 30px rgba(15, 23, 42, 0.05);
}

.saas-pill {
    display: inline-block;
    background: #dcfce7;
    color: #166534;
    font-size: 12px;
    font-weight: 700;
    padding: 5px 12px;
    border-radius: 999px;
    margin-bottom: 12px;
}

.saas-hero h1 {
    font-size: 32px;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.15;
    margin: 0 0 10px 0;
}

.saas-hero p {
    font-size: 15px;
    color: #475569;
    margin: 0;
    line-height: 1.55;
}

.saas-preview-card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
    animation: subtleFloat 4.5s ease-in-out infinite;
}

.mini-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 0;
    border-bottom: 1px solid #e2e8f0;
    font-size: 13px;
}

.mini-row:last-child {
    border-bottom: none;
}

.tag-ok {
    background: #dcfce7;
    color: #15803d;
    font-weight: 700;
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 6px;
}

.tag-blue {
    background: #dbeafe;
    color: #1d4ed8;
    font-weight: 700;
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 6px;
}

[data-testid="stForm"], [data-testid="stMetric"] {
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 16px !important;
    padding: 18px !important;
    box-shadow: 0 6px 20px rgba(15, 23, 42, 0.04) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(37, 99, 235, 0.09) !important;
}

.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #0f172a !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 10px !important;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #2563eb !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14) !important;
}

.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
    background: #1d4ed8 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.2rem !important;
    transition: all 0.18s ease !important;
}

.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
    background: #1e40af !important;
    transform: translateY(-1px);
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #f1f5f9;
    padding: 6px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    color: #334155 !important;
    font-weight: 600;
    padding: 8px 16px;
}

.stTabs [aria-selected="true"] {
    background: #ffffff !important;
    color: #1d4ed8 !important;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
}
</style>
""", unsafe_allow_html=True)

TN_FLAG_SVG = (
    '<svg width="20" height="14" viewBox="0 0 30 20" xmlns="http://www.w3.org/2000/svg" style="border-radius:2px;vertical-align:middle;">'
    '<rect width="30" height="20" fill="#E70013"/>'
    '<circle cx="15" cy="10" r="5" fill="#FFFFFF"/>'
    '<circle cx="16.2" cy="10" r="3.8" fill="#E70013"/>'
    '<polygon points="17.2,10 15.1,10.7 15.1,9.3" fill="#FFFFFF"/>'
    '<circle cx="16.8" cy="10" r="1.4" fill="#FFFFFF"/>'
    '</svg>'
)

st.markdown(
    f'<div class="top-announce">'
    f'<div>⚡ <strong>BizPulse AI Suite</strong> — Qualification CRM, Nettoyage Data &amp; SQL, et Tarification E-Commerce</div>'
    f'<div style="display:flex;align-items:center;gap:12px;">'
    f'<span class="tn-badge">{TN_FLAG_SVG} TN • FR / AR</span>'
    f'<span style="font-size:12px;color:#cbd5e1;">Devise : <strong>TND (DT)</strong></span>'
    f'<span style="font-size:12px;color:#86efac;font-weight:600;">● Solution Tunisienne</span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

nav_cols = st.columns(3)
modules_meta = [
    ("crm", "🤝  Smart CRM & IA", "Analyse prospects & devis"),
    ("data", "📊  Data Cleaner & SQL", "CSV/Excel & requêtes SQL"),
    ("ecom", "🛒  E-Commerce Hub", "Marges, prix & fiches produits"),
]

for idx, (key, label, sub) in enumerate(modules_meta):
    with nav_cols[idx]:
        is_sel = st.session_state.active_module == key
        btn_label = f"● {label} — {sub}" if is_sel else f"{label} — {sub}"
        if st.button(btn_label, key=f"top_nav_{key}", use_container_width=True):
            st.session_state.active_module = key
            st.rerun()

left_hero, right_hero = st.columns([1.45, 1], gap="large")

with left_hero:
    st.markdown(
        '<div class="saas-hero">'
        '<div class="saas-pill">✓ Suite IA Prête à l\'emploi</div>'
        '<h1>Pilotez vos ventes, vos données et vos marges</h1>'
        '<p>Centralisez la qualification des prospects, le nettoyage de fichiers CSV/Excel et la simulation de prix e-commerce dans une interface claire et rapide.</p>'
        '</div>',
        unsafe_allow_html=True
    )

with right_hero:
    st.markdown(
        '<div class="saas-preview-card">'
        '<div style="font-size:12px;font-weight:700;color:#64748b;margin-bottom:8px;">APERÇU DES MODULES</div>'
        '<div class="mini-row"><span>1. Smart CRM & IA</span><span class="tag-blue">Leads & Devis</span></div>'
        '<div class="mini-row"><span>2. Data Cleaner & SQL</span><span class="tag-ok">Nettoyage & SQL</span></div>'
        '<div class="mini-row"><span>3. E-Commerce Hub</span><span class="tag-blue">Prix & Fiches</span></div>'
        '</div>',
        unsafe_allow_html=True
    )

st.divider()

if st.session_state.active_module == "crm":
    render_crm()
elif st.session_state.active_module == "data":
    render_data_sql()
elif st.session_state.active_module == "ecom":
    render_ecommerce()
