import streamlit as st
from google import genai
import os

def get_gemini_client():
    api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

def render_ecommerce():
    st.title("🛒 E-Commerce Catalog & Pricing Hub")
    st.markdown("Calculez vos marges en **TND (DT)**, simulez vos prix de vente et générez des fiches produits optimisées par IA.")

    tab1, tab2 = st.tabs(["💰 Simulateur Prix & Marge (DT)", "✍️ Générateur Fiche Produit IA"])

    with tab1:
        st.subheader("Calculateur de rentabilité produit (Dinar Tunisien)")
        col1, col2 = st.columns(2)

        with col1:
            cout_achat = st.number_input("Coût d'achat / fabrication unitaire (DT)", min_value=0.0, value=25.000, step=0.500, format="%.3f")
            frais_logistique = st.number_input("Frais livraison / emballage / pub par unité (DT)", min_value=0.0, value=8.000, step=0.500, format="%.3f")
            tva_pct = st.number_input("TVA / taxes (%)", min_value=0.0, max_value=100.0, value=19.0, step=1.0)

        with col2:
            marge_cible_pct = st.slider("Marge nette cible (% sur coût total)", min_value=5, max_value=200, value=40)
            quantite = st.number_input("Volume estimé (unités)", min_value=1, value=100, step=10)

        cout_revient = cout_achat + frais_logistique
        prix_ht = cout_revient * (1 + marge_cible_pct / 100.0)
        prix_ttc = prix_ht * (1 + tva_pct / 100.0)
        benefice_unitaire = prix_ht - cout_revient
        benefice_total = benefice_unitaire * quantite

        st.divider()
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Coût de revient", f"{cout_revient:.3f} DT")
        m2.metric("Prix conseillé HT", f"{prix_ht:.3f} DT")
        m3.metric("Prix conseillé TTC", f"{prix_ttc:.3f} DT")
        m4.metric(f"Bénéfice HT ({quantite} u.)", f"{benefice_total:.3f} DT")

    with tab2:
        st.subheader("Rédaction automatique de fiche produit")
        nom_produit = st.text_input("Nom du produit / référence", placeholder="Ex: Écouteurs filaires Type-C Pro")
        caracteristiques = st.text_area(
            "Caractéristiques clés & public cible",
            placeholder="Ex: Son clair, micro intégré, câble résistant, idéal télétravail et appels quotidiens"
        )
        ton = st.selectbox("Style de rédaction", ["Professionnel & rassurant", "Dynamique & promo", "Technique & précis"])
        langue = st.selectbox("Langue de la fiche", ["Français", "Anglais", "Arabe"])

        if st.button("Générer la fiche produit"):
            client = get_gemini_client()
            if not client:
                st.error("Clé GEMINI_API_KEY manquante dans les Secrets Streamlit.")
            elif not nom_produit.strip():
                st.warning("Veuillez saisir le nom du produit.")
            else:
                with st.spinner("Rédaction en cours..."):
                    prompt = (
                        f"Tu es un expert e-commerce et copywriting. Rédige une fiche produit attractive en {langue} "
                        f"avec un ton '{ton}' pour :\n"
                        f"Produit : {nom_produit}\n"
                        f"Détails : {caracteristiques}\n\n"
                        "Inclus : un titre accrocheur, un paragraphe descriptif court, 4 points forts (puces), "
                        "et un appel à l'action final."
                    )
                    try:
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt
                        )
                        st.markdown(response.text)
                    except Exception as e:
                        st.error(f"Erreur API Gemini : {e}")
