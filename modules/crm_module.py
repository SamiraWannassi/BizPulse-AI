import streamlit as st
import pandas as pd
from google import genai
import os
from datetime import datetime


def get_gemini_client():
    api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)


def init_crm_state():
    if "crm_leads" not in st.session_state:
        st.session_state.crm_leads = [
            {
                "Date": "2026-12-01",
                "Client": "Karim Mansouri",
                "Entreprise": "Tunis Tech SARL",
                "Besoin": "Tableau de bord ventes & automatisation relances",
                "Budget_DT": 2400.000,
                "Statut": "Qualifié"
            },
            {
                "Date": "2026-12-05",
                "Client": "Sonia Trabelsi",
                "Entreprise": "Medina Distribution",
                "Besoin": "Nettoyage base clients & requêtes SQL",
                "Budget_DT": 1650.000,
                "Statut": "En discussion"
            }
        ]


def render_crm():
    init_crm_state()

    st.markdown("### 🤝 Smart CRM & AI Sales Assistant")
    st.caption("Qualifiez vos prospects, suivez votre pipeline en **DT** et préparez vos offres et relances.")

    tab1, tab2, tab3 = st.tabs([
        "📥 Nouveaux Prospects",
        "📊 Pipeline & Leads",
        "✉️ Générateur d'Offre & Relance"
    ])

    with tab1:
        st.subheader("Analyser un message client avec l'IA")
        with st.form("crm_lead_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                client_name = st.text_input("Nom du Client / Contact", placeholder="Ex: Youssef Gharbi")
                company = st.text_input("Entreprise", placeholder="Ex: Carthage Logistics")
            with col2:
                budget_dt = st.number_input(
                    "Budget estimé (DT)",
                    min_value=0.0,
                    value=1500.000,
                    step=100.000,
                    format="%.3f"
                )
                statut = st.selectbox("Statut initial", ["Nouveau", "Qualifié", "En discussion", "Gagné"])

            message = st.text_area(
                "Message / Demande du client",
                placeholder="Collez ici l'email ou le message du client..."
            )
            submitted = st.form_submit_button("Analyser et ajouter au pipeline")

        if submitted:
            if not client_name.strip() or not message.strip():
                st.warning("Veuillez renseigner au moins le nom du client et son message.")
            else:
                client = get_gemini_client()
                ai_summary = message.strip()

                if client:
                    with st.spinner("Analyse du message par l'IA..."):
                        prompt = (
                            "Tu es un assistant commercial B2B en Tunisie. Résume cette demande client en 1 phrase claire "
                            "et précise son besoin principal + niveau d'urgence.\n\n"
                            f"Client : {client_name} ({company})\n"
                            f"Message : {message}"
                        )
                        try:
                            res = client.models.generate_content(
                                model="gemini-2.5-flash",
                                contents=prompt
                            )
                            if res.text:
                                ai_summary = res.text.strip()
                        except Exception as e:
                            st.info(f"Ajout direct effectué (note IA : {e})")

                st.session_state.crm_leads.append({
                    "Date": datetime.now().strftime("%Y-%m-%d"),
                    "Client": client_name.strip(),
                    "Entreprise": company.strip() or "Non précisée",
                    "Besoin": ai_summary,
                    "Budget_DT": float(budget_dt),
                    "Statut": statut
                })
                st.success(f"Prospect '{client_name}' ajouté au pipeline.")

    with tab2:
        df_leads = pd.DataFrame(st.session_state.crm_leads)
        total_pipeline = df_leads["Budget_DT"].sum() if not df_leads.empty else 0.0
        nb_leads = len(df_leads)
        nb_qualifies = int((df_leads["Statut"] == "Qualifié").sum()) if not df_leads.empty else 0

        m1, m2, m3 = st.columns(3)
        m1.metric("Prospects suivis", nb_leads)
        m2.metric("Prospects qualifiés", nb_qualifies)
        m3.metric("Potentiel pipeline", f"{total_pipeline:.3f} DT")

        st.dataframe(df_leads, use_container_width=True)

        if not df_leads.empty:
            csv_export = df_leads.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Exporter le pipeline (CSV)",
                data=csv_export,
                file_name="bizpulse_pipeline_crm.csv",
                mime="text/csv"
            )

    with tab3:
        st.subheader("Préparer une proposition commerciale & un message de relance")
        c1, c2 = st.columns(2)
        with c1:
            offre_client = st.text_input("Destinataire", placeholder="Ex: Karim Mansouri — Tunis Tech SARL")
            offre_montant = st.number_input("Montant proposé (DT)", min_value=0.0, value=2400.000, step=50.000, format="%.3f")
        with c2:
            offre_delai = st.text_input("Délai estimé", value="7 jours ouvrables")
            type_texte = st.selectbox("Type de rédaction", ["Proposition commerciale structurée", "Message de relance poli"])

        offre_details = st.text_area(
            "Périmètre & livrables inclus",
            placeholder="Ex: Connexion données, tableaux de bord interactifs, formation rapide et support..."
        )

        if st.button("Générer avec l'IA"):
            client = get_gemini_client()
            if not client:
                st.error("Clé GEMINI_API_KEY manquante dans les Secrets Streamlit.")
            elif not offre_details.strip():
                st.warning("Veuillez décrire le périmètre ou la demande.")
            else:
                with st.spinner("Rédaction en cours..."):
                    prompt = (
                        f"Rédige en français professionnel et clair : {type_texte}.\n"
                        f"Client : {offre_client or 'Client'}\n"
                        f"Montant : {offre_montant:.3f} DT\n"
                        f"Délai : {offre_delai}\n"
                        f"Détails : {offre_details}\n"
                        "Utilise une mise en forme soignée, sans jargon inutile."
                    )
                    try:
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt
                        )
                        st.markdown(response.text)
                    except Exception as e:
                        st.error(f"Erreur API Gemini : {e}")
