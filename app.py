import streamlit as st
from modules.crm_module import render_crm
from modules.data_sql_module import render_data_sql
from modules.ecommerce_module import render_ecommerce

st.set_page_config(
    page_title="BizPulse AI — Business Operations & Analytics Suite",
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

.stApp {
    background: linear-gradient(180deg, #f8fafc 0%, #eff6ff 55%, #e2e8f0 100%);
    color: #0f172a;
}

.block-container {
    max-width: 1220px;
    padding-top: 2.8rem !important;
    padding-bottom: 3rem !important;
}

/* ---------- Bandeau du haut ---------- */
.top-announce {
    background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
    color: #ffffff;
    font-size: 13px;
    font-weight: 500;
    padding: 11px 18px;
    border-radius: 13px;
    margin-bottom: 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.18);
}

.top-announce div, .top-announce span, .top-announce strong {
    color: #ffffff !important;
}

.tn-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    padding: 4px 11px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 700;
}

/* ---------- Sidebar ---------- */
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
}

.brand-title {
    font-size: 19px;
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

/* Boutons de la sidebar : alignés à gauche */
section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    justify-content: flex-start !important;
    text-align: left !important;
    margin-bottom: 6px !important;
}

/* Module INACTIF : discret (fond transparent) */
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"],
section[data-testid="stSidebar"] button[kind="secondary"] {
    background: transparent !important;
    color: #334155 !important;
    border: 1px solid transparent !important;
    box-shadow: none !important;
    font-weight: 600 !important;
}

section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover,
section[data-testid="stSidebar"] button[kind="secondary"]:hover {
    background: #eff6ff !important;
    color: #1d4ed8 !important;
    border: 1px solid #bfdbfe !important;
    transform: none !important;
    box-shadow: none !important;
}

/* Module ACTIF : bleu plein */
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"],
section[data-testid="stSidebar"] button[kind="primary"] {
    background: #2563eb !important;
    color: #ffffff !important;
    border: 1px solid #1d4ed8 !important;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.28) !important;
    transform: none !important;
}

/* ---------- Boutons d'action (hors sidebar) : style plus sobre ---------- */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: #2563eb;
    color: #ffffff !important;
    border: 1px solid #1d4ed8 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 0.55rem 1.2rem !important;
    box-shadow: 0 2px 6px rgba(37, 99, 235, 0.22) !important;
    transition: background 0.12s ease, box-shadow 0.12s ease !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: #1d4ed8 !important;
    color: #ffffff !important;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3) !important;
}

.stButton > button:active,
.stDownloadButton > button:active,
[data-testid="stFormSubmitButton"] > button:active {
    box-shadow: 0 1px 3px rgba(37, 99, 235, 0.25) !important;
}

/* ---------- Cartes, champs, onglets ---------- */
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

/* ---------- Pied de page ---------- */
.app-footer {
    margin-top: 48px;
    padding: 18px 4px 6px 4px;
    border-top: 1px solid #cbd5e1;
    text-align: center;
    font-size: 12.5px;
    line-height: 1.6;
    color: #475569 !important;
}

.app-footer strong {
    color: #1e293b !important;
}
</style>
""", unsafe_allow_html=True)

# Drapeau tunisien (SVG) : disque blanc, croissant rouge, étoile rouge visible
TN_FLAG_SVG = (
    '<svg width="28" height="19" viewBox="0 0 30 20" xmlns="http://www.w3.org/2000/svg" '
    'style="border-radius:3px;vertical-align:middle;">'
    '<rect width="30" height="20" fill="#E70013"/>'
    '<circle cx="15" cy="10" r="6.5" fill="#FFFFFF"/>'
    '<circle cx="14" cy="10" r="5" fill="#E70013"/>'
    '<circle cx="15.4" cy="10" r="4" fill="#FFFFFF"/>'
    '<polygon points="16,7.6 16.56,9.22 18.28,9.26 16.91,10.3 17.41,11.94 16,10.96 '
    '14.59,11.94 15.09,10.3 13.72,9.26 15.44,9.22" fill="#E70013"/>'
    '</svg>'
)

MODULES = {
    "crm": {"nav": "🤝  Smart CRM & IA"},
    "data": {"nav": "📊  Data Cleaner & SQL"},
    "ecom": {"nav": "🛒  E-Commerce Hub"},
}

with st.sidebar:
    st.markdown(
        '<div class="brand-card">'
        '<p class="brand-title">⚡ BizPulse AI</p>'
        '<p class="brand-sub">Business & Data Suite</p>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="nav-title">Modules</div>', unsafe_allow_html=True)

    for key, info in MODULES.items():
        is_active = st.session_state.active_module == key
        if st.button(
            info["nav"],
            key=f"nav_{key}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
        ):
            st.session_state.active_module = key
            st.rerun()

st.markdown(
    f'<div class="top-announce">'
    f'<div>⚡ <strong>BizPulse AI</strong> — Business Operations &amp; Analytics Suite</div>'
    f'<div style="display:flex;align-items:center;gap:10px;">'
    f'<span class="tn-badge">{TN_FLAG_SVG} Tunisie • FR / AR</span>'
    f'<span style="font-size:12px;"><strong>TND (DT)</strong></span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

# NB: le bloc "sheet-header" (titre + description) a été supprimé :
# chaque module affiche déjà son propre titre, donc il apparaissait en double.

if st.session_state.active_module == "crm":
    render_crm()
elif st.session_state.active_module == "data":
    render_data_sql()
elif st.session_state.active_module == "ecom":
    render_ecommerce()

st.markdown(
    '<div class="app-footer">'
    '<div><strong>© 2026 BizPulse AI</strong>. Tous droits réservés.</div>'
    '<div>🔒 Vos données ne sont pas enregistrées dans une base de données : elles restent dans votre session. '
    'Les textes envoyés à l\'IA (messages clients, demandes SQL, fiches produits) sont traités par l\'API Google Gemini. '
    'Évitez d\'y saisir des informations sensibles (mots de passe, données bancaires).</div>'
    '</div>',
    unsafe_allow_html=True
)
