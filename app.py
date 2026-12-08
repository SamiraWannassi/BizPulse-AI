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

# Motif géométrique / grille subtile en SVG pour le fond (pas de blanc plat)
BG_PATTERN_SVG = (
    "data:image/svg+xml,"
    "%3Csvg width='64' height='64' viewBox='0 0 64 64' xmlns='http://www.w3.org/2000/svg'%3E"
    "%3Cg fill='none' stroke='%236366f1' stroke-opacity='0.07' stroke-width='1'%3E"
    "%3Cpath d='M0 32h64M32 0v64'/%3E"
    "%3Ccircle cx='32' cy='32' r='6'/%3E"
    "%3C/g%3E%3C/svg%3E"
)

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #0f172a;
}}

/* Fond avec dégradé doux + image motif SVG */
.stApp {{
    background-color: #eef2ff;
    background-image:
        radial-gradient(circle at 12% 15%, rgba(99, 102, 241, 0.14), transparent 36%),
        radial-gradient(circle at 88% 20%, rgba(14, 165, 233, 0.13), transparent 38%),
        radial-gradient(circle at 50% 90%, rgba(16, 185, 129, 0.10), transparent 42%),
        url("{BG_PATTERN_SVG}");
    background-attachment: fixed;
    color: #0f172a;
}}

h1, h2, h3, h4, p, label, .stMarkdown, .stRadio label, .stCheckbox label {{
    color: #0f172a !important;
}}

/* Apparition douce et calme */
@keyframes gentleFadeIn {{
    0% {{
        opacity: 0;
        transform: translateY(8px);
    }}
    100% {{
        opacity: 1;
        transform: translateY(0);
    }}
}}

/* Mouvement léger et apaisant (sans gêner la lecture) */
@keyframes gentleFloat {{
    0%, 100% {{
        transform: translateY(0px);
    }}
    50% {{
        transform: translateY(-4px);
    }}
}}

.block-container {{
    animation: gentleFadeIn 0.45s ease-out;
    padding-top: 1.8rem !important;
}}

.biz-hero {{
    background: linear-gradient(120deg, rgba(255, 255, 255, 0.92), rgba(238, 242, 255, 0.92));
    border: 1px solid rgba(99, 102, 241, 0.22);
    border-radius: 18px;
    padding: 20px 26px;
    margin-bottom: 20px;
    box-shadow: 0 10px 26px rgba(15, 23, 42, 0.06);
    backdrop-filter: blur(8px);
}}

.biz-hero-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 18px;
    flex-wrap: wrap;
}}

.biz-badge {{
    display: inline-block;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    background: rgba(79, 70, 229, 0.12);
    color: #4338ca !important;
    border: 1px solid rgba(79, 70, 229, 0.25);
    margin-bottom: 8px;
}}

.biz-title {{
    font-size: 28px;
    font-weight: 800;
    margin: 0;
    color: #1e1b4b !important;
}}

.biz-sub {{
    color: #475569 !important;
    font-size: 14px;
    margin-top: 5px;
    margin-bottom: 0;
}}

.biz-float-art {{
    animation: gentleFloat 4.5s ease-in-out infinite;
    flex-shrink: 0;
}}

/* Cartes de modules */
.mod-banner {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    background: rgba(255, 255, 255, 0.94);
    border-radius: 16px;
    padding: 16px 22px;
    margin-bottom: 18px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.04);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}}

.mod-banner:hover {{
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(79, 70, 229, 0.09);
}}

.mod-banner-title {{
    font-size: 20px;
    font-weight: 800;
    margin: 0;
    color: #0f172a !important;
}}

.mod-banner-desc {{
    font-size: 13px;
    color: #475569 !important;
    margin: 4px 0 0 0;
}}

[data-testid="stForm"], [data-testid="stMetric"] {{
    background: rgba(255, 255, 255, 0.95) !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 15px !important;
    padding: 16px 18px !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04) !important;
    transition: transform 0.22s ease, box-shadow 0.22s ease !important;
}}

[data-testid="stMetric"]:hover {{
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(79, 70, 229, 0.10) !important;
}}

.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div {{
    background-color: #ffffff !important;
    color: #0f172a !important;
    border: 1.5px solid #cbd5e1 !important;
    border-radius: 10px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}}

.stTextInput input:focus, .stTextArea textarea:focus {{
    border-color: #4f46e5 !important;
    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.14) !important;
}}

.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {{
    background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.52rem 1.2rem !important;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.22) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
}}

.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {{
    transform: translateY(-1.5px) !important;
    box-shadow: 0 7px 16px rgba(79, 70, 229, 0.32) !important;
}}

.stTabs [data-baseweb="tab-list"] {{
    gap: 8px;
    background-color: rgba(226, 232, 240, 0.85);
    padding: 5px;
    border-radius: 12px;
}}

.stTabs [data-baseweb="tab"] {{
    border-radius: 9px;
    color: #334155 !important;
    font-weight: 600;
    padding: 8px 16px;
}}

.stTabs [aria-selected="true"] {{
    background-color: #ffffff !important;
    color: #4f46e5 !important;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08);
}}

section[data-testid="stSidebar"] {{
    background: rgba(255, 255, 255, 0.96) !important;
    border-right: 1px solid #e2e8f0;
}}
</style>
""", unsafe_allow_html=True)

HERO_ART = """
<div class="biz-float-art">
  <svg width="86" height="64" viewBox="0 0 86 64" fill="none" xmlns="http://www.w3.org/2000/svg">
    <rect x="4" y="8" width="54" height="44" rx="10" fill="#eef2ff" stroke="#6366f1" stroke-width="2"/>
    <circle cx="18" cy="21" r="4" fill="#6366f1"/>
    <rect x="28" y="18" width="20" height="5" rx="2.5" fill="#a5b4fc"/>
    <path d="M14 42L25 32L34 38L48 25" stroke="#4f46e5" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="66" cy="42" r="14" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>
    <path d="M66 36V48M60 42H72" stroke="#0284c7" stroke-width="2.2" stroke-linecap="round"/>
  </svg>
</div>
"""

CRM_ART = """
<div class="biz-float-art">
  <svg width="76" height="56" viewBox="0 0 76 56" fill="none" xmlns="http://www.w3.org/2000/svg">
    <rect x="4" y="6" width="68" height="44" rx="10" fill="#eef2ff" stroke="#4f46e5" stroke-width="1.8"/>
    <circle cx="22" cy="23" r="6" fill="#6366f1" fill-opacity="0.25" stroke="#4f46e5" stroke-width="1.8"/>
    <path d="M13 39C14.5 34.5 18 32.5 22 32.5C26 32.5 29.5 34.5 31 39" stroke="#4f46e5" stroke-width="1.8" stroke-linecap="round"/>
    <rect x="37" y="18" width="26" height="5" rx="2.5" fill="#4f46e5"/>
    <rect x="37" y="28" width="18" height="5" rx="2.5" fill="#a5b4fc"/>
  </svg>
</div>
"""

DATA_ART = """
<div class="biz-float-art">
  <svg width="76" height="56" viewBox="0 0 76 56" fill="none" xmlns="http://www.w3.org/2000/svg">
    <rect x="4" y="6" width="68" height="44" rx="10" fill="#ecfdf5" stroke="#059669" stroke-width="1.8"/>
    <rect x="16" y="30" width="8" height="12" rx="2" fill="#34d399"/>
    <rect x="29" y="22" width="8" height="20" rx="2" fill="#10b981"/>
    <rect x="42" y="16" width="8" height="26" rx="2" fill="#059669"/>
    <circle cx="57" cy="21" r="6" fill="#d1fae5" stroke="#059669" stroke-width="1.8"/>
  </svg>
</div>
"""

ECOM_ART = """
<div class="biz-float-art">
  <svg width="76" height="56" viewBox="0 0 76 56" fill="none" xmlns="http://www.w3.org/2000/svg">
    <rect x="4" y="6" width="68" height="44" rx="10" fill="#fff7ed" stroke="#ea580c" stroke-width="1.8"/>
    <path d="M17 19H22L26.5 35H46L51 23H24" stroke="#ea580c" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="28" cy="40" r="2.8" fill="#ea580c"/>
    <circle cx="44" cy="40" r="2.8" fill="#ea580c"/>
  </svg>
</div>
"""

with st.sidebar:
    st.markdown("## ⚡ BizPulse AI")
    st.caption("Suite Intelligente • CRM, Data & E-Commerce")
    st.divider()

    menu = st.radio(
        "Modules actifs",
        ["1. Smart CRM & IA", "2. Data Cleaner & SQL", "3. E-Commerce Hub"],
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("**Statut système**")
    st.success("● Moteur IA Connecté")

st.markdown(f"""
<div class="biz-hero">
  <div class="biz-hero-row">
    <div>
      <div class="biz-badge">✨ AI BUSINESS SUITE</div>
      <h1 class="biz-title">BizPulse AI Platform</h1>
      <p class="biz-sub">Qualification prospects, nettoyage data & SQL, et tarification e-commerce.</p>
    </div>
    {HERO_ART}
  </div>
</div>
""", unsafe_allow_html=True)

if menu == "1. Smart CRM & IA":
    st.markdown(f"""
    <div class="mod-banner" style="border-left: 4px solid #4f46e5;">
      <div>
        <h3 class="mod-banner-title">🤝 Smart CRM & AI Sales Assistant</h3>
        <p class="mod-banner-desc">Analysez les demandes clients, suivez le pipeline et préparez des devis rapides.</p>
      </div>
      {CRM_ART}
    </div>
    """, unsafe_allow_html=True)
    render_crm()

elif menu == "2. Data Cleaner & SQL":
    st.markdown(f"""
    <div class="mod-banner" style="border-left: 4px solid #059669;">
      <div>
        <h3 class="mod-banner-title">📊 Smart Data Cleaner & SQL Assistant</h3>
        <p class="mod-banner-desc">Nettoyez vos fichiers CSV/Excel et générez des requêtes SQL propres.</p>
      </div>
      {DATA_ART}
    </div>
    """, unsafe_allow_html=True)
    render_data_sql()

elif menu == "3. E-Commerce Hub":
    st.markdown(f"""
    <div class="mod-banner" style="border-left: 4px solid #ea580c;">
      <div>
        <h3 class="mod-banner-title">🛒 E-Commerce Catalog & Pricing Hub</h3>
        <p class="mod-banner-desc">Simulez vos coûts, marges et prix de vente, puis rédigez des fiches produits.</p>
      </div>
      {ECOM_ART}
    </div>
    """, unsafe_allow_html=True)
    render_ecommerce()
