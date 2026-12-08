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

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #0f172a;
}

/* Fond clair, frais et moderne */
.stApp {
    background: linear-gradient(180deg, #f8fafc 0%, #eff6ff 55%, #e2e8f0 100%);
    color: #0f172a;
}

.block-container {
    max-width: 1220px;
    padding-top: 2.8rem !important;
    padding-bottom: 3rem !important;
}

/* Barre supérieure claire et bien visible */
.top-announce {
    background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
    color: #ffffff;
    font-size: 13px;
    font-weight: 500;
    padding: 11px 18px;
    border-radius: 13px;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    box-shadow: 0 4px 0 #172554, 0 8px 18px rgba(37, 99, 235, 0.2);
}

.top-announce div, .top-announce span, .top-announce strong {
    color: #ffffff !important;
}

.tn-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    padding: 4px 10px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 700;
}

/* Sidebar 3al isar */
section[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #cbd5e1 !important;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 2.2rem !important;
}

.brand-card {
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-left: 4px solid #2563eb;
    border-radius: 13px;
    padding: 14px;
    margin-bottom: 16px;
    box-shadow: 0 3px 0 #bfdbfe;
}

.brand-title {
    font-size: 20px;
    font-weight: 800;
    color: #1e3a8a !important;
    margin: 0;
}

.brand-sub {
    font-size: 12.5px;
    font-weight: 600;
    color: #475569 !important;
    margin: 4px 0 0 0;
}

.nav-title {
    font-size: 11.5px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #475569 !important;
    margin: 10px 0 10px 2px;
}

/* Boutons 3D Pro bleu clair / bleu roi */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(180deg, #3b82f6 0%, #2563eb 100%) !important;
    color: #ffffff !important;
    border: 1px solid #1d4ed8 !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 0.6rem 1.2rem !important;
    box-shadow: 0 4px 0 #1e40af, 0 8px 16px rgba(37, 99, 235, 0.22) !important;
    transform: translateY(0px) !important;
    transition: all 0.12s ease !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: linear-gradient(180deg, #60a5fa 0%, #3b82f6 100%) !important;
    color: #ffffff !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 0 #1e40af, 0 12px 20px rgba(37, 99, 235, 0.28) !important;
}

.stButton > button:active,
.stDownloadButton > button:active,
[data-testid="stFormSubmitButton"] > button:active {
    transform: translateY(3px) !important;
    box-shadow: 0 1px 0 #1e40af, 0 3px 6px rgba(37, 99, 235, 0.2) !important;
}

section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    text-align: left !important;
    justify-content: flex-start !important;
    margin-bottom: 8px !important;
}

/* Header principal */
.sheet-header {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-top: 4px solid #2563eb;
    border-radius: 15px;
    padding: 20px 24px;
    margin-bottom: 18px;
    box-shadow: 0 4px 0 #e2e8f0, 0 8px 20px rgba(15, 23, 42, 0.04);
}

.sheet-header h1 {
    font-size: 25px;
    font-weight: 800;
    color: #0f172a !important;
    margin: 0 0 6px 0;
}

.sheet-header p {
    font-size: 14px;
    font-weight: 500;
    color: #334155 !important;
    margin: 0;
}

/* Cartes, formulaires et inputs */
[data-testid="stForm"], [data-testid="stMetric"] {
    background: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 15px !important;
    padding: 16px 18px !important;
    box-shadow: 0 3px 0 #e2e8f0, 0 6px 14px rgba(15, 23, 42, 0.04) !important;
}

.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #0f172a !important;
    border: 1.5px solid #94a3b8 !important;
    border-radius: 10px !important;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #2563eb !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15) !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #ffffff;
    padding: 6px;
    border-radius: 12px;
    border: 1px solid #cbd5e1;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    color: #334155 !important;
    font-weight: 700;
    padding: 8px 16px;
}

.stTabs [aria-selected="true"] {
    background: #eff6ff !important;
    color: #1d4ed8 !important;
    border-bottom: 2px solid #2563eb !important;
}
</style>
""", unsafe_allow_html=True)

# Drapeau Tunisien authentique (cercle blanc + croissant rouge décalé à droite + étoile rouge)
TN_FLAG_SVG = (
    '<svg width="20" height="14" viewBox="0 0 30 20" xmlns="http://www.w3.org/2000/svg" style="border-radius:2px;vertical-align:middle;">'
    '<rect width="30" height="20" fill="#E70013"/>'
    '<circle cx="14.5" cy="10" r="5.2" fill="#FFFFFF"/>'
    '<circle cx="15.7" cy="10" r="3.9" fill="#E70013"/>'
    '<polygon points="17.6,7.8 18.1,9.3 19.7,9.3 18.4,10.2 18.9,11.7 17.6,10.8 16.3,11.7 16.8,10.2 15.5,9.3 17.1,9.3" fill="#E70013"/>'
    '</svg>'
)

MODULES = {
    "crm": {
        "nav": "🤝  Smart CRM & IA",
        "title": "Smart CRM & AI Sales Assistant",
        "desc": "Qualification des prospects et suivi commercial intelligent."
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
        '<div class="brand-card">'
        '<p class="brand-title">⚡ BizPulse AI</p>'
        '<p class="brand-sub">Suite B2B & Data • Tunisie</p>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="nav-title">Modules</div>', unsafe_allow_html=True)

    for key, info in MODULES.items():
        is_active = st.session_state.active_module == key
        label = f"▸  {info['nav']}" if is_active else f"   {info['nav']}"
        if st.button(label, key=f"blue_nav_{key}", use_container_width=True):
            st.session_state.active_module = key
            st.rerun()

    st.divider()
    st.markdown("**État du service**")
    st.success("● IA Gemini Connectée")

st.markdown(
    f'<div class="top-announce">'
    f'<div>⚡ <strong>BizPulse AI Suite</strong> — CRM Intelligent, Data &amp; SQL, E-Commerce</div>'
    f'<div style="display:flex;align-items:center;gap:12px;">'
    f'<span class="tn-badge">{TN_FLAG_SVG} TN • FR / AR</span>'
    f'<span style="font-size:12px;">Devise : <strong>TND (DT)</strong></span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

current = MODULES[st.session_state.active_module]

st.markdown(
    f'<div class="sheet-header">'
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
    render_ecommerce()import streamlit as st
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

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #0f172a;
}

/* Fond clair, frais et moderne */
.stApp {
    background: linear-gradient(180deg, #f8fafc 0%, #eff6ff 55%, #e2e8f0 100%);
    color: #0f172a;
}

.block-container {
    max-width: 1220px;
    padding-top: 2.8rem !important;
    padding-bottom: 3rem !important;
}

/* Barre supérieure claire et bien visible */
.top-announce {
    background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
    color: #ffffff;
    font-size: 13px;
    font-weight: 500;
    padding: 11px 18px;
    border-radius: 13px;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    box-shadow: 0 4px 0 #172554, 0 8px 18px rgba(37, 99, 235, 0.2);
}

.top-announce div, .top-announce span, .top-announce strong {
    color: #ffffff !important;
}

.tn-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    padding: 4px 10px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 700;
}

/* Sidebar 3al isar */
section[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #cbd5e1 !important;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 2.2rem !important;
}

.brand-card {
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-left: 4px solid #2563eb;
    border-radius: 13px;
    padding: 14px;
    margin-bottom: 16px;
    box-shadow: 0 3px 0 #bfdbfe;
}

.brand-title {
    font-size: 20px;
    font-weight: 800;
    color: #1e3a8a !important;
    margin: 0;
}

.brand-sub {
    font-size: 12.5px;
    font-weight: 600;
    color: #475569 !important;
    margin: 4px 0 0 0;
}

.nav-title {
    font-size: 11.5px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #475569 !important;
    margin: 10px 0 10px 2px;
}

/* Boutons 3D Pro bleu clair / bleu roi */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(180deg, #3b82f6 0%, #2563eb 100%) !important;
    color: #ffffff !important;
    border: 1px solid #1d4ed8 !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 0.6rem 1.2rem !important;
    box-shadow: 0 4px 0 #1e40af, 0 8px 16px rgba(37, 99, 235, 0.22) !important;
    transform: translateY(0px) !important;
    transition: all 0.12s ease !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: linear-gradient(180deg, #60a5fa 0%, #3b82f6 100%) !important;
    color: #ffffff !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 0 #1e40af, 0 12px 20px rgba(37, 99, 235, 0.28) !important;
}

.stButton > button:active,
.stDownloadButton > button:active,
[data-testid="stFormSubmitButton"] > button:active {
    transform: translateY(3px) !important;
    box-shadow: 0 1px 0 #1e40af, 0 3px 6px rgba(37, 99, 235, 0.2) !important;
}

section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    text-align: left !important;
    justify-content: flex-start !important;
    margin-bottom: 8px !important;
}

/* Header principal */
.sheet-header {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-top: 4px solid #2563eb;
    border-radius: 15px;
    padding: 20px 24px;
    margin-bottom: 18px;
    box-shadow: 0 4px 0 #e2e8f0, 0 8px 20px rgba(15, 23, 42, 0.04);
}

.sheet-header h1 {
    font-size: 25px;
    font-weight: 800;
    color: #0f172a !important;
    margin: 0 0 6px 0;
}

.sheet-header p {
    font-size: 14px;
    font-weight: 500;
    color: #334155 !important;
    margin: 0;
}

/* Cartes, formulaires et inputs */
[data-testid="stForm"], [data-testid="stMetric"] {
    background: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 15px !important;
    padding: 16px 18px !important;
    box-shadow: 0 3px 0 #e2e8f0, 0 6px 14px rgba(15, 23, 42, 0.04) !important;
}

.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #0f172a !important;
    border: 1.5px solid #94a3b8 !important;
    border-radius: 10px !important;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #2563eb !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15) !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #ffffff;
    padding: 6px;
    border-radius: 12px;
    border: 1px solid #cbd5e1;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    color: #334155 !important;
    font-weight: 700;
    padding: 8px 16px;
}

.stTabs [aria-selected="true"] {
    background: #eff6ff !important;
    color: #1d4ed8 !important;
    border-bottom: 2px solid #2563eb !important;
}
</style>
""", unsafe_allow_html=True)

# Drapeau Tunisien authentique (cercle blanc + croissant rouge décalé à droite + étoile rouge)
TN_FLAG_SVG = (
    '<svg width="20" height="14" viewBox="0 0 30 20" xmlns="http://www.w3.org/2000/svg" style="border-radius:2px;vertical-align:middle;">'
    '<rect width="30" height="20" fill="#E70013"/>'
    '<circle cx="14.5" cy="10" r="5.2" fill="#FFFFFF"/>'
    '<circle cx="15.7" cy="10" r="3.9" fill="#E70013"/>'
    '<polygon points="17.6,7.8 18.1,9.3 19.7,9.3 18.4,10.2 18.9,11.7 17.6,10.8 16.3,11.7 16.8,10.2 15.5,9.3 17.1,9.3" fill="#E70013"/>'
    '</svg>'
)

MODULES = {
    "crm": {
        "nav": "🤝  Smart CRM & IA",
        "title": "Smart CRM & AI Sales Assistant",
        "desc": "Qualification des prospects et suivi commercial intelligent."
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
        '<div class="brand-card">'
        '<p class="brand-title">⚡ BizPulse AI</p>'
        '<p class="brand-sub">Suite B2B & Data • Tunisie</p>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="nav-title">Modules</div>', unsafe_allow_html=True)

    for key, info in MODULES.items():
        is_active = st.session_state.active_module == key
        label = f"▸  {info['nav']}" if is_active else f"   {info['nav']}"
        if st.button(label, key=f"blue_nav_{key}", use_container_width=True):
            st.session_state.active_module = key
            st.rerun()

    st.divider()
    st.markdown("**État du service**")
    st.success("● IA Gemini Connectée")

st.markdown(
    f'<div class="top-announce">'
    f'<div>⚡ <strong>BizPulse AI Suite</strong> — CRM Intelligent, Data &amp; SQL, E-Commerce</div>'
    f'<div style="display:flex;align-items:center;gap:12px;">'
    f'<span class="tn-badge">{TN_FLAG_SVG} TN • FR / AR</span>'
    f'<span style="font-size:12px;">Devise : <strong>TND (DT)</strong></span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

current = MODULES[st.session_state.active_module]

st.markdown(
    f'<div class="sheet-header">'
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
