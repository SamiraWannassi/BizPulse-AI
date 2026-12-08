import streamlit as st
from modules.crm_module import render_crm
from modules.data_sql_module import render_data_sql
from modules.ecommerce_module import render_ecommerce

st.set_page_config(
    page_title="BizPulse AI — Odoo-Style Suite",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "active_module" not in st.session_state:
    st.session_state.active_module = "crm"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #111827;
}

/* Fond clair type ERP Odoo */
.stApp {
    background: linear-gradient(180deg, #f9fafb 0%, #f3f4f6 100%);
    color: #111827;
}

.block-container {
    max-width: 1220px;
    padding-top: 1.1rem !important;
    padding-bottom: 3rem !important;
}

/* Barre supérieure prune foncé type Odoo + touche Tunisie */
.odoo-topbar {
    background: linear-gradient(90deg, #714B67 0%, #583850 100%);
    color: #ffffff;
    padding: 9px 18px;
    border-radius: 12px;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    box-shadow: 0 4px 0 #3f2639, 0 8px 18px rgba(113, 75, 103, 0.22);
}

.odoo-topbar div, .odoo-topbar span, .odoo-topbar strong {
    color: #ffffff !important;
}

.tn-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    padding: 3px 10px;
    border-radius: 7px;
    font-size: 12px;
    font-weight: 700;
}

/* Sidebar Odoo claire */
section[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #e5e7eb !important;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.1rem !important;
}

.odoo-brand-box {
    background: #faf7fa;
    border: 1px solid #e7dce5;
    border-left: 4px solid #714B67;
    border-radius: 12px;
    padding: 13px 14px;
    margin-bottom: 16px;
    box-shadow: 0 3px 0 #e7dce5;
}

.odoo-brand-title {
    font-size: 19px;
    font-weight: 800;
    color: #583850 !important;
    margin: 0;
}

.odoo-brand-sub {
    font-size: 12px;
    font-weight: 600;
    color: #4b5563 !important;
    margin: 3px 0 0 0;
}

.odoo-nav-label {
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: #6b7280 !important;
    margin: 10px 0 10px 2px;
}

/* Boutons 3D Pro style Odoo (Prune / Teal) */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(180deg, #875A7B 0%, #714B67 100%) !important;
    color: #ffffff !important;
    border: 1px solid #583850 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 0.58rem 1.15rem !important;
    box-shadow: 0 4px 0 #472c40, 0 8px 16px rgba(113, 75, 103, 0.22) !important;
    transform: translateY(0px) !important;
    transition: all 0.12s ease !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: linear-gradient(180deg, #966689 0%, #7c5271 100%) !important;
    color: #ffffff !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 0 #472c40, 0 12px 20px rgba(113, 75, 103, 0.28) !important;
}

.stButton > button:active,
.stDownloadButton > button:active,
[data-testid="stFormSubmitButton"] > button:active {
    transform: translateY(3px) !important;
    box-shadow: 0 1px 0 #472c40, 0 3px 6px rgba(113, 75, 103, 0.2) !important;
}

section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    text-align: left !important;
    justify-content: flex-start !important;
    margin-bottom: 8px !important;
}

/* Header fiche type formulaire Odoo */
.odoo-sheet-header {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-top: 4px solid #017e84;
    border-radius: 14px;
    padding: 18px 24px;
    margin-bottom: 18px;
    box-shadow: 0 3px 0 #e5e7eb, 0 8px 20px rgba(17, 24, 39, 0.04);
}

.odoo-sheet-header h1 {
    font-size: 25px;
    font-weight: 800;
    color: #111827 !important;
    margin: 0 0 5px 0;
}

.odoo-sheet-header p {
    font-size: 14px;
    font-weight: 500;
    color: #4b5563 !important;
    margin: 0;
}

/* Cartes KPI / Formulaires / Inputs */
[data-testid="stForm"], [data-testid="stMetric"] {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 14px !important;
    padding: 16px 18px !important;
    box-shadow: 0 3px 0 #e5e7eb, 0 6px 14px rgba(17, 24, 39, 0.03) !important;
}

.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #111827 !important;
    border: 1.5px solid #d1d5db !important;
    border-radius: 9px !important;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #714B67 !important;
    box-shadow: 0 0 0 3px rgba(113, 75, 103, 0.15) !important;
}

/* Onglets style Odoo */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: #ffffff;
    padding: 6px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    color: #374151 !important;
    font-weight: 700;
    padding: 8px 16px;
}

.stTabs [aria-selected="true"] {
    background: #f5eff4 !important;
    color: #714B67 !important;
    border-bottom: 2px solid #714B67 !important;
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

MODULES = {
    "crm": {
        "nav": "🤝  Smart CRM & IA",
        "title": "Smart CRM & AI Sales Assistant",
        "desc": "Qualification des prospects, suivi commercial et génération rapide de devis."
    },
    "data": {
        "nav": "📊  Data Cleaner & SQL",
        "title": "Smart Data Cleaner & SQL Assistant",
        "desc": "Nettoyage de fichiers CSV/Excel et génération de requêtes SQL propres."
    },
    "ecom": {
        "nav": "🛒  E-Commerce Hub",
        "title": "E-Commerce Catalog & Pricing Hub",
        "desc": "Calcul de rentabilité en DT, simulation de prix et fiches produits IA."
    }
}

with st.sidebar:
    st.markdown(
        '<div class="odoo-brand-box">'
        '<p class="odoo-brand-title">⚡ BizPulse AI</p>'
        '<p class="odoo-brand-sub">ERP Modulaire • Tunisie</p>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="odoo-nav-label">Applications</div>', unsafe_allow_html=True)

    for key, info in MODULES.items():
        is_active = st.session_state.active_module == key
        label = f"▸  {info['nav']}" if is_active else f"   {info['nav']}"
        if st.button(label, key=f"odoo_nav_{key}", use_container_width=True):
            st.session_state.active_module = key
            st.rerun()

    st.divider()
    st.markdown("**État du service**")
    st.success("● Moteur IA Actif")

st.markdown(
    f'<div class="odoo-topbar">'
    f'<div>⚡ <strong>BizPulse AI</strong> — Suite Métier CRM, Data &amp; E-Commerce</div>'
    f'<div style="display:flex;align-items:center;gap:12px;">'
    f'<span class="tn-pill">{TN_FLAG_SVG} TN • FR / AR</span>'
    f'<span style="font-size:12px;">Devise : <strong>TND (DT)</strong></span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

current = MODULES[st.session_state.active_module]

st.markdown(
    f'<div class="odoo-sheet-header">'
    f'<h1>{current["title"]}</h1>'
    f'<p>{current["desc"]}</p>'
    f'</div>',
    unsafe_allow_html=True
)

if st.session_state.active_module == "crm":
    render_crm()
elif st.session_state.active_module == "data":
    render_data_sql()
elif st.session_state.active_module == "ecom":
    render_ecommerce()
