import math
from urllib.parse import quote

import numpy as np
import pandas as pd
import streamlit as st

from modules.ai_utils import AIError, generate

TONS = ["Professionnel & rassurant", "Dynamique & promo", "Technique & précis"]
LANGUES = ["Français", "Arabe", "Darija tunisienne (lettres latines)", "Anglais"]
PLATEFORMES = ["Site e-commerce", "Facebook / Instagram", "WhatsApp Business"]


# ------------------------------------------------------------------ Outils
def fmt(value, unit="DT"):
    return f"{value:,.3f} {unit}".replace(",", " ")


def simulate(cout_achat, frais, frais_fixes, tva, marge_pct, quantite, taux_retour, arrondi):
    """Calcule prix, marge et bénéfice pour une marge cible donnée."""
    cout_revient = cout_achat + frais
    prix_ht_cible = cout_revient * (1 + marge_pct / 100.0)
    prix_ttc_cible = prix_ht_cible * (1 + tva / 100.0)
    prix_ttc = math.ceil(prix_ttc_cible * 2) / 2 if arrondi else prix_ttc_cible  # arrondi au 0.500 DT supérieur
    prix_ht = prix_ttc / (1 + tva / 100.0)

    marge_unitaire = prix_ht - cout_revient
    marge_sur_prix = (marge_unitaire / prix_ht * 100) if prix_ht > 0 else 0.0

    retournes = quantite * taux_retour / 100.0
    vendus = quantite - retournes
    ca_ht = vendus * prix_ht

    # Hypothèses : produit retourné remis en stock, frais de livraison perdus sur chaque colis expédié
    contribution_par_colis = (1 - taux_retour / 100.0) * (prix_ht - cout_achat) - frais
    benefice = quantite * contribution_par_colis - frais_fixes
    seuil = (frais_fixes / contribution_par_colis) if contribution_par_colis > 0 else None

    return {
        "cout_revient": cout_revient, "prix_ht": prix_ht, "prix_ttc": prix_ttc,
        "marge_unitaire": marge_unitaire, "marge_sur_prix": marge_sur_prix,
        "retournes": retournes, "vendus": vendus, "ca_ht": ca_ht,
        "contribution": contribution_par_colis, "benefice": benefice, "seuil": seuil,
    }


# ------------------------------------------------------------------ Onglet 1 : simulateur
def render_simulator_tab():
    st.subheader("Calculateur de rentabilité produit (Dinar Tunisien)")
    col1, col2 = st.columns(2)

    with col1:
        cout_achat = st.number_input("Coût d'achat / fabrication unitaire (DT)", min_value=0.0, value=25.000,
                                     step=0.500, format="%.3f")
        frais = st.number_input("Frais livraison / emballage / pub par unité (DT)", min_value=0.0, value=8.000,
                                step=0.500, format="%.3f")
        frais_fixes = st.number_input("Frais fixes à amortir (DT)", min_value=0.0, value=300.000, step=50.000,
                                      format="%.3f",
                                      help="Campagne pub globale, stock initial, outils... Sert à calculer le seuil de rentabilité.")
        tva = st.number_input("TVA / taxes (%)", min_value=0.0, max_value=100.0, value=19.0, step=1.0)

    with col2:
        marge_pct = st.slider("Marge nette cible (% sur coût de revient)", min_value=5, max_value=200, value=40)
        quantite = st.number_input("Volume estimé (colis expédiés)", min_value=1, value=100, step=10)
        taux_retour = st.slider("Taux de retour (%)", min_value=0, max_value=50, value=5,
                                help="Part des colis refusés ou retournés (courant en paiement à la livraison).")
        arrondi = st.checkbox("Arrondir le prix TTC au 0.500 DT supérieur (ex: 54.978 → 55.000)", value=False)

    r = simulate(cout_achat, frais, frais_fixes, tva, marge_pct, quantite, taux_retour, arrondi)
    st.session_state.ecom_prix_ttc = round(r["prix_ttc"], 3)
    st.session_state.ecom_last = {
        "prix_ttc": r["prix_ttc"],
        "benefice": r["benefice"],
        "marge": r["marge_sur_prix"],
        "seuil": math.ceil(r["seuil"]) if r["seuil"] is not None else None,
    }

    st.divider()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Coût de revient", fmt(r["cout_revient"]))
    m2.metric("Prix conseillé HT", fmt(r["prix_ht"]))
    m3.metric("Prix conseillé TTC", fmt(r["prix_ttc"]))
    m4.metric("Marge sur prix de vente", f"{r['marge_sur_prix']:.1f} %")

    n1, n2, n3, n4 = st.columns(4)
    n1.metric(f"Bénéfice net ({quantite} colis)", fmt(r["benefice"]))
    if r["seuil"] is None:
        n2.metric("Seuil de rentabilité", "Jamais")
    elif frais_fixes == 0:
        n2.metric("Seuil de rentabilité", "Aucun frais fixe")
    else:
        n2.metric("Seuil de rentabilité", f"{math.ceil(r['seuil'])} colis")
    n3.metric("Chiffre d'affaires HT net", fmt(r["ca_ht"]))
    n4.metric("Colis retournés", f"{r['retournes']:.0f}")

    if r["contribution"] <= 0:
        st.error("Avec ce prix et ce taux de retour, chaque colis expédié vous fait perdre de l'argent. "
                 "Augmentez la marge ou réduisez les frais.")
    elif r["benefice"] < 0:
        st.warning("Le volume estimé est inférieur au seuil de rentabilité : vous ne couvrez pas vos frais fixes.")
    else:
        st.success("Le volume estimé dépasse le seuil de rentabilité.")

    st.caption("Hypothèses : le produit retourné est remis en stock, mais les frais de livraison sont perdus. "
               "La marge sur prix de vente est calculée sur le prix HT.")

    # Graphiques
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("**Bénéfice net selon le volume de colis**")
        max_q = max(int(quantite * 2), int(math.ceil(r["seuil"] * 1.5)) if r["seuil"] else 0, 20)
        volumes = list(range(0, max_q + 1, max(1, max_q // 25)))
        chart_vol = pd.DataFrame({
            "Colis": volumes,
            "Bénéfice net (DT)": [q * r["contribution"] - frais_fixes for q in volumes],
        }).set_index("Colis")
        st.line_chart(chart_vol)
    with g2:
        st.markdown("**Bénéfice net selon la marge cible**")
        marges = list(range(5, 201, 5))
        chart_marge = pd.DataFrame({
            "Marge cible (%)": marges,
            "Bénéfice net (DT)": [
                simulate(cout_achat, frais, frais_fixes, tva, m, quantite, taux_retour, arrondi)["benefice"]
                for m in marges
            ],
        }).set_index("Marge cible (%)")
        st.line_chart(chart_marge)

    # Export
    summary = pd.DataFrame({
        "Indicateur": [
            "Coût d'achat (DT)", "Frais par unité (DT)", "Frais fixes (DT)", "TVA (%)", "Marge cible (%)",
            "Taux de retour (%)", "Volume (colis)", "Coût de revient (DT)", "Prix HT (DT)", "Prix TTC (DT)",
            "Marge sur prix de vente (%)", "Bénéfice net (DT)", "Seuil de rentabilité (colis)",
        ],
        "Valeur": [
            cout_achat, frais, frais_fixes, tva, marge_pct, taux_retour, quantite,
            round(r["cout_revient"], 3), round(r["prix_ht"], 3), round(r["prix_ttc"], 3),
            round(r["marge_sur_prix"], 1), round(r["benefice"], 3),
            math.ceil(r["seuil"]) if r["seuil"] is not None else "Jamais",
        ],
    })
    st.download_button("Exporter la simulation (CSV)",
                       data=summary.to_csv(index=False).encode("utf-8-sig"),
                       file_name="simulation_prix_marge.csv", mime="text/csv")


# ------------------------------------------------------------------ Onglet 2 : comparateur
def render_compare_tab():
    st.subheader("Comparer plusieurs produits")
    st.caption("Modifiez le tableau, ajoutez des lignes avec le + en bas. Les prix de vente sont TTC.")

    default = pd.DataFrame({
        "Produit": ["Écouteurs Type-C Pro", "Coque téléphone", "Chargeur rapide 20W"],
        "Coût_achat": [25.0, 6.0, 18.0],
        "Frais_unitaires": [8.0, 4.0, 6.0],
        "Prix_TTC": [59.0, 19.0, 39.0],
        "TVA_%": [19.0, 19.0, 19.0],
        "Volume": [100, 300, 150],
    })

    edited = st.data_editor(
        default, num_rows="dynamic", use_container_width=True, key="ecom_compare",
        column_config={
            "Coût_achat": st.column_config.NumberColumn("Coût d'achat (DT)", min_value=0.0, format="%.3f"),
            "Frais_unitaires": st.column_config.NumberColumn("Frais / unité (DT)", min_value=0.0, format="%.3f"),
            "Prix_TTC": st.column_config.NumberColumn("Prix de vente TTC (DT)", min_value=0.0, format="%.3f"),
            "TVA_%": st.column_config.NumberColumn("TVA (%)", min_value=0.0, max_value=100.0),
            "Volume": st.column_config.NumberColumn("Volume (unités)", min_value=0, step=10),
        },
    )

    df = edited.copy()
    df = df[df["Produit"].notna() & (df["Produit"].astype(str).str.strip() != "")]
    if df.empty:
        st.info("Ajoutez au moins un produit dans le tableau pour lancer la comparaison.")
        return

    for col in ["Coût_achat", "Frais_unitaires", "Prix_TTC", "TVA_%", "Volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    prix_ht = df["Prix_TTC"] / (1 + df["TVA_%"] / 100.0)
    cout = df["Coût_achat"] + df["Frais_unitaires"]
    df["Prix_HT"] = prix_ht
    df["Bénéfice_unitaire"] = prix_ht - cout
    df["Marge_%"] = np.where(prix_ht > 0, (prix_ht - cout) / prix_ht * 100, 0.0)
    df["Bénéfice_total"] = df["Bénéfice_unitaire"] * df["Volume"]
    df = df.sort_values("Bénéfice_total", ascending=False).reset_index(drop=True)

    best = df.iloc[0]
    st.success(f"Produit le plus rentable : {best['Produit']} ({fmt(best['Bénéfice_total'])} de bénéfice HT).")

    st.dataframe(
        df[["Produit", "Prix_HT", "Bénéfice_unitaire", "Marge_%", "Volume", "Bénéfice_total"]],
        use_container_width=True, hide_index=True,
        column_config={
            "Prix_HT": st.column_config.NumberColumn("Prix HT", format="%.3f DT"),
            "Bénéfice_unitaire": st.column_config.NumberColumn("Bénéfice / unité", format="%.3f DT"),
            "Marge_%": st.column_config.ProgressColumn("Marge", min_value=0, max_value=100, format="%.1f %%"),
            "Bénéfice_total": st.column_config.NumberColumn("Bénéfice total", format="%.3f DT"),
        },
    )
    st.markdown("**Bénéfice total par produit (DT)**")
    st.bar_chart(df.set_index("Produit")["Bénéfice_total"])

    if (df["Bénéfice_unitaire"] < 0).any():
        perdants = ", ".join(df.loc[df["Bénéfice_unitaire"] < 0, "Produit"].astype(str))
        st.warning(f"Vous perdez de l'argent sur chaque vente de : {perdants}.")

    st.download_button("Exporter la comparaison (CSV)",
                       data=df.to_csv(index=False).encode("utf-8-sig"),
                       file_name="comparaison_produits.csv", mime="text/csv")


# ------------------------------------------------------------------ Onglet 3 : fiche produit
def render_product_sheet_tab():
    st.subheader("Rédaction automatique de fiche produit")

    nom_produit = st.text_input("Nom du produit / référence", placeholder="Ex: Écouteurs filaires Type-C Pro")
    caracteristiques = st.text_area(
        "Caractéristiques clés & public cible",
        placeholder="Ex: Son clair, micro intégré, câble résistant, idéal télétravail et appels quotidiens",
    )

    c1, c2 = st.columns(2)
    with c1:
        plateforme = st.selectbox("Où publier la fiche ?", PLATEFORMES)
        ton = st.selectbox("Style de rédaction", TONS)
    with c2:
        langue = st.selectbox("Langue de la fiche", LANGUES)
        prix = st.number_input("Prix de vente TTC à afficher (DT, 0 = ne pas afficher)", min_value=0.0,
                               value=float(st.session_state.get("ecom_prix_ttc", 0.0)),
                               step=0.500, format="%.3f")

    livraison = st.checkbox("Mentionner la livraison partout en Tunisie et le paiement à la livraison", value=True)

    if st.button("Générer la fiche produit"):
        if not nom_produit.strip():
            st.warning("Veuillez saisir le nom du produit.")
            return

        if plateforme == "Facebook / Instagram":
            format_demande = (
                "Format : publication pour réseaux sociaux. Accroche forte en première ligne, texte court et aéré, "
                "quelques émojis bien choisis, 4 points forts en lignes courtes, appel à l'action (commander en MP ou par WhatsApp), "
                "puis 8 à 10 hashtags pertinents dont des hashtags locaux (ex: #Tunisie)."
            )
        elif plateforme == "WhatsApp Business":
            format_demande = (
                "Format : message court (moins de 100 mots) à envoyer sur WhatsApp, avec 3 points forts en lignes courtes, "
                "quelques émojis et une question finale pour inviter à commander."
            )
        else:
            format_demande = (
                "Format : fiche produit de site e-commerce avec un titre accrocheur, un paragraphe descriptif court, "
                "4 points forts (puces), et un appel à l'action final."
            )

        extras = []
        if prix > 0:
            extras.append(f"Prix : {prix:.3f} DT TTC (à mettre en avant).")
        if livraison:
            extras.append("Mentionne la livraison partout en Tunisie et le paiement à la livraison.")

        prompt = (
            f"Tu es un expert e-commerce et copywriting pour le marché tunisien. Rédige en {langue} "
            f"avec un ton '{ton}' pour :\n"
            f"Produit : {nom_produit}\n"
            f"Détails : {caracteristiques}\n"
            f"{' '.join(extras)}\n\n"
            f"{format_demande}\n"
            "N'invente pas de caractéristiques techniques absentes des détails fournis."
        )
        with st.spinner("Rédaction en cours..."):
            try:
                st.session_state.ecom_fiche = generate(prompt)
            except AIError as e:
                st.error(str(e))

    fiche = st.session_state.get("ecom_fiche")
    if fiche:
        st.markdown(fiche)
        with st.expander("Copier le texte"):
            st.code(fiche, language=None)
        st.link_button("Partager sur WhatsApp", f"https://wa.me/?text={quote(fiche)}")


# ------------------------------------------------------------------ Entrée
def render_ecommerce():
    st.title("🛒 E-Commerce Catalog & Pricing Hub")
    st.markdown("Calculez vos marges en **TND (DT)**, simulez vos prix de vente et générez des fiches produits "
                "optimisées par IA.")

    tab1, tab2, tab3 = st.tabs([
        "💰 Simulateur Prix & Marge (DT)",
        "⚖️ Comparateur de produits",
        "✍️ Générateur Fiche Produit IA",
    ])
    with tab1:
        render_simulator_tab()
    with tab2:
        render_compare_tab()
    with tab3:
        render_product_sheet_tab()
