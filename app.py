import streamlit as st
from modules.crm_module import render_crm
from modules.data_sql_module import render_data_sql
from modules.ecommerce_module import render_ecommerce

st.set_page_config(
    page_title="BizPulse AI — Enterprise Suite",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "active_module" not in st.session_state:
    st.session_state.active_module = "crm"

BG_GRID = (
    "data:image/svg+xml,"
    "%3Csvg width='48' height='48' viewBox='0 0 48 48' xmlns='http://www.w3.org/2000/svg'%3E"
    "%3Cpath d='M48 0H0v48' fill='none' stroke='%234f46e5' stroke-opacity='0.05' stroke-width='1'/%3E"
    "%3C/svg%3E"
)

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #0f172a;
}}

.stApp {{
    background-color: #f4f7fb;
    background-image:
        radial-gradient(circle at 10% 10%, rgba(79, 70, 229, 0.08), transparent 35%),
        radial-gradient(circle at 90% 15%, rgba(14, 165, 233, 0.08), transparent 35%),
        url("{BG_GRID}");
    background-attachment: fixed;
}}

@keyframes smoothEnter {{
    from {{ opacity: 0; transform: translateY(6px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}

.block-container {{
    animation: smoothEnter 0.35s ease-out;
    padding-top: 1.5rem !important;
    max-width: 1200px;
}}

/* Sidebar claire et structurée */
section[data-testid="stSidebar"] {{
    background: #ffffff !important;
    border-right: 1px solid #e2e8f0 !important;
}}

section[data-testid="stSidebar"] .block-container {{
    animation: none !important;
    padding-top: 1.2rem !important;
}}

.brand-box {{
    padding: 10px 12px;
    border-radius: 12px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    margin-bottom: 14px;
}}

.brand-name {{
    font-size: 19px;
    font-weight: 800;
    color: #0f172a;
    margin: 0;
}}

.brand-tag {{
    font-size: 12px;
    color: #64748b;
    margin: 2px 0 0 0;
}}

.nav-label {{
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #64748b;
    margin: 10px 0 8px 4px;
}}

/* Boutons de navigation dans la sidebar */
section[data-testid="stSidebar"] .stButton > button {{
    width: 100%;
    text-align: left !important;
    justify-content: flex-start !important;
    border-radius: 10px !important;
    padding: 10px 14px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    margin-bottom: 6px !important;
    transition: all 0.18s ease !important;
}}

/* Header principal simple et propre */
.top-header {{
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 18px 24px;
    margin-bottom: 18px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
}}

.top-header h1 {{
    font-size: 24px;
    font-weight: 800;
    margin: 0;
    color: #0f172a;
}}

.top-header p {{
    font-size: 13.5px;
    color: #475569;
    margin: 4px 0 0 0;
}}

.status-pill {{
    background: #ecfdf5;
    color: #047857;
    border: 1px solid #a7f3d0;
    font-size: 12px;
    font-weight: 700;
    padding: 6px 12px;
    border-radius: 999px;
    white-space: nowrap;
}}

/* Cartes et inputs */
[data-testid="stForm"], [data-testid="stMetric"] {{
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 14px !important;
    padding: 16px !important;
    box-shadow: 0 3px 12px rgba(15, 23, 42, 0.03) !important;
}}

.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div {{
    background-color: #ffffff !important;
    color: #0f172a !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 10px !important;
}}

.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {{
    background: #4f46e5 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: transform 0.15s ease, background-color 0.15s ease !important;
}}

.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {{
    background: #4338ca !important;
    transform: translateY(-1px);
}}
</style>
""", unsafe_allow_html=True)

MODULES = {
    "crm": {
        "nav": "🤝  Smart CRM & IA",
        "title": "Smart CRM & AI Sales Assistant",
        "desc": "Analyse des demandes clients, qualification des leads et génération de devis."
    },
    "data": {
        "nav": "📊  Data Cleaner & SQL",
        "title": "Smart Data Cleaner & SQL Assistant",
        "desc": "Nettoyage rapide de fichiers CSV/Excel et génération de requêtes SQL."
    },
    "ecom": {
        "nav": "🛒  E-Commerce Hub",
        "title": "E-Commerce Catalog & Pricing Hub",
        "desc": "Simulation des marges, calcul des prix de vente et rédaction de fiches produits."
    }
}

with st.sidebar:
    st.markdown(
        '<div class="brand-box">'
        '<p class="brand-name">⚡ BizPulse AI</p>'
        '<p class="brand-tag">Business & Data Suite</p>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="nav-label">Navigation</div>', unsafe_allow_html=True)

    for key, info in MODULES.items():
        is_active = st.session_state.active_module == key
        label = f"▸ {info['nav']}" if is_active else info["nav"]
        if st.button(label, key=f"nav_{key}", use_container_width=True):
            st.session_state.active_module = key
            st.rerun()

    st.divider()
    st.caption("Moteur IA : Gemini actif")

current = MODULES[st.session_state.active_module]

st.markdown(
    f'<div class="top-header">'
    f'<div><h1>{current["title"]}</h1><p>{current["desc"]}</p></div>'
    f'<div class="status-pill">● En ligne</div>'
    f'</div>',
    unsafe_allow_html=True
)

if st.session_state.active_module == "crm":
    render_crm()
elif st.session_state.active_module == "data":
    render_data_sql()
elif st.session_state.active_module == "ecom":
    render_ecommerce()
