import json
import re
from datetime import datetime
from urllib.parse import quote

import pandas as pd
import streamlit as st

from modules.ai_utils import AIError, generate, has_api_key

STATUTS = ["Nouveau", "Qualifié", "En discussion", "Gagné"]
LANGUES = ["Français", "Arabe", "Darija tunisienne (lettres latines)", "Anglais"]


# ------------------------------------------------------------------ Outils
def temperature(score):
    """Retourne l'étiquette de température selon le score (0-100)."""
    if score >= 70:
        return "🔥 Chaud"
    if score >= 40:
        return "🟡 Tiède"
    return "❄️ Froid"


def heuristic_score(budget, message):
    """Score de secours (sans IA) basé sur le budget et des mots-clés."""
    score = 30
    if budget >= 2000:
        score += 25
    elif budget >= 1000:
        score += 15
    elif budget >= 500:
        score += 8
    text = message.lower()
    if any(k in text for k in ["urgent", "rapidement", "asap", "demain", "cette semaine", "vite", "3ajel"]):
        score += 20
    if any(k in text for k in ["devis", "prix", "tarif", "commande", "acheter", "offre"]):
        score += 15
    return min(score, 100)


def analyze_lead(name, company, message, budget):
    """Analyse un message client. Renvoie (résumé, score, urgence)."""
    fallback = (message.strip(), heuristic_score(budget, message), "Moyenne")
    if not has_api_key():
        return fallback

    prompt = (
        "Tu es un assistant commercial B2B en Tunisie. Analyse ce prospect.\n"
        "Réponds UNIQUEMENT en JSON avec ces clés :\n"
        '- "resume" : 1 phrase claire sur le besoin principal\n'
        '- "score" : entier 0-100 (probabilité de conclure, selon budget, urgence, clarté du besoin)\n'
        '- "urgence" : "Haute", "Moyenne" ou "Faible"\n\n'
        f"Client : {name} ({company})\n"
        f"Budget annoncé : {budget:.3f} DT\n"
        f"Message : {message}"
    )
    try:
        raw = re.sub(r"```json|```", "", generate(prompt, json_mode=True)).strip()
        data = json.loads(raw)
        score = max(0, min(100, int(data.get("score", fallback[1]))))
        return (
            str(data.get("resume") or fallback[0]).strip(),
            score,
            str(data.get("urgence") or "Moyenne"),
        )
    except AIError as e:
        st.info(f"Prospect ajouté sans analyse IA : {e}")
        return fallback
    except Exception:
        st.info("Prospect ajouté avec un score estimé (réponse IA illisible).")
        return fallback


def whatsapp_link(phone, text):
    digits = re.sub(r"\D", "", phone or "")
    if not digits:
        return None
    if len(digits) == 8:  # numéro tunisien sans indicatif
        digits = "216" + digits
    return f"https://wa.me/{digits}?text={quote(text)}"


# ------------------------------------------------------------------ Données
def demo_leads():
    return [
        {"Date": "2026-12-01", "Client": "Karim Mansouri", "Entreprise": "Tunis Tech SARL",
         "Besoin": "Tableau de bord ventes & automatisation relances", "Budget_DT": 2400.0,
         "Statut": "Qualifié", "Score": 82, "Urgence": "Haute", "Telephone": "20123456"},
        {"Date": "2026-12-05", "Client": "Sonia Trabelsi", "Entreprise": "Medina Distribution",
         "Besoin": "Nettoyage base clients & requêtes SQL", "Budget_DT": 1650.0,
         "Statut": "En discussion", "Score": 64, "Urgence": "Moyenne", "Telephone": "98123456"},
        {"Date": "2026-12-07", "Client": "Youssef Gharbi", "Entreprise": "Carthage Logistics",
         "Besoin": "Suivi des livraisons et rapports hebdomadaires", "Budget_DT": 900.0,
         "Statut": "Nouveau", "Score": 38, "Urgence": "Faible", "Telephone": ""},
        {"Date": "2026-11-28", "Client": "Amel Ben Salah", "Entreprise": "Boutique Sidi Bou",
         "Besoin": "Catalogue produits et fiches e-commerce", "Budget_DT": 980.0,
         "Statut": "Gagné", "Score": 91, "Urgence": "Haute", "Telephone": "55123456"},
    ]


def init_crm_state():
    if "crm_leads" not in st.session_state:
        st.session_state.crm_leads = demo_leads()
    # Compatibilité avec d'anciens leads sans score
    for lead in st.session_state.crm_leads:
        lead.setdefault("Score", heuristic_score(lead.get("Budget_DT", 0), lead.get("Besoin", "")))
        lead.setdefault("Urgence", "Moyenne")
        lead.setdefault("Telephone", "")


# ------------------------------------------------------------------ Vues
def render_new_lead_tab():
    st.subheader("Analyser un message client avec l'IA")
    with st.form("crm_lead_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            client_name = st.text_input("Nom du Client / Contact", placeholder="Ex: Youssef Gharbi")
            company = st.text_input("Entreprise", placeholder="Ex: Carthage Logistics")
            phone = st.text_input("Téléphone / WhatsApp (optionnel)", placeholder="Ex: 20 123 456")
        with col2:
            budget_dt = st.number_input("Budget estimé (DT)", min_value=0.0, value=1500.000,
                                        step=100.000, format="%.3f")
            statut = st.selectbox("Statut initial", STATUTS)

        message = st.text_area("Message / Demande du client",
                               placeholder="Collez ici l'email ou le message du client...")
        submitted = st.form_submit_button("Analyser et ajouter au pipeline")

    if not submitted:
        return

    if not client_name.strip() or not message.strip():
        st.warning("Veuillez renseigner au moins le nom du client et son message.")
        return

    with st.spinner("Analyse du message par l'IA..."):
        resume, score, urgence = analyze_lead(client_name, company, message, budget_dt)

    st.session_state.crm_leads.append({
        "Date": datetime.now().strftime("%Y-%m-%d"),
        "Client": client_name.strip(),
        "Entreprise": company.strip() or "Non précisée",
        "Besoin": resume,
        "Budget_DT": float(budget_dt),
        "Statut": statut,
        "Score": score,
        "Urgence": urgence,
        "Telephone": phone.strip(),
    })
    st.success(f"Prospect « {client_name.strip()} » ajouté au pipeline.")
    r1, r2, r3 = st.columns(3)
    r1.metric("Score du lead", f"{score}/100")
    r2.metric("Température", temperature(score))
    r3.metric("Urgence", urgence)
    st.caption(f"Résumé IA : {resume}")


def render_kanban(leads):
    cols = st.columns(len(STATUTS))
    for col, statut in zip(cols, STATUTS):
        items = [(i, l) for i, l in enumerate(leads) if l["Statut"] == statut]
        total = sum(l["Budget_DT"] for _, l in items)
        with col:
            st.markdown(f"**{statut}** ({len(items)})")
            st.caption(f"{total:,.0f} DT".replace(",", " "))
            for i, lead in items:
                with st.container(border=True):
                    st.markdown(f"**{lead['Client']}**")
                    st.caption(lead["Entreprise"])
                    st.markdown(f"{temperature(lead['Score'])} · {lead['Score']}/100")
                    st.markdown(f"{lead['Budget_DT']:,.0f} DT".replace(",", " "))
                    new_statut = st.selectbox(
                        "Déplacer vers", STATUTS, index=STATUTS.index(statut),
                        key=f"move_{i}_{statut}", label_visibility="collapsed",
                    )
                    if new_statut != statut:
                        lead["Statut"] = new_statut
                        st.rerun()


def render_pipeline_tab():
    leads = st.session_state.crm_leads

    if not leads:
        st.info("Votre pipeline est vide. Ajoutez un prospect dans l'onglet « Nouveaux Prospects » "
                "ou chargez les données de démo.")
        if st.button("Charger les données de démo"):
            st.session_state.crm_leads = demo_leads()
            st.rerun()
        return

    df = pd.DataFrame(leads)
    total_pipeline = df["Budget_DT"].sum()
    nb_gagnes = int((df["Statut"] == "Gagné").sum())
    taux = (nb_gagnes / len(df)) * 100 if len(df) else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Prospects suivis", len(df))
    m2.metric("Prospects chauds 🔥", int((df["Score"] >= 70).sum()))
    m3.metric("Potentiel pipeline", f"{total_pipeline:,.0f} DT".replace(",", " "))
    m4.metric("Taux de conversion", f"{taux:.0f} %")

    vue = st.radio("Affichage", ["Kanban", "Tableau", "Graphiques"], horizontal=True,
                   label_visibility="collapsed")

    if vue == "Kanban":
        render_kanban(leads)

    elif vue == "Tableau":
        view = df.copy()
        view["Température"] = view["Score"].apply(temperature)
        st.dataframe(
            view[["Date", "Client", "Entreprise", "Besoin", "Budget_DT", "Statut", "Score", "Température"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Budget_DT": st.column_config.NumberColumn("Budget", format="%.3f DT"),
                "Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%d"),
            },
        )

    else:
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**Entonnoir : prospects par statut**")
            counts = df["Statut"].value_counts().reindex(STATUTS, fill_value=0)
            st.bar_chart(counts)
        with g2:
            st.markdown("**Valeur du pipeline par statut (DT)**")
            valeurs = df.groupby("Statut")["Budget_DT"].sum().reindex(STATUTS, fill_value=0)
            st.bar_chart(valeurs)

    st.divider()
    b1, b2, _ = st.columns([1, 1, 2])
    with b1:
        st.download_button(
            "Exporter le pipeline (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="bizpulse_pipeline_crm.csv",
            mime="text/csv",
        )
    with b2:
        if st.button("Recharger les données de démo"):
            st.session_state.crm_leads = demo_leads()
            st.rerun()


def render_offer_tab():
    st.subheader("Préparer une proposition commerciale & un message de relance")
    leads = st.session_state.crm_leads

    choix = st.selectbox(
        "Prospect du pipeline (optionnel)",
        ["Saisie manuelle"] + [f"{l['Client']} — {l['Entreprise']}" for l in leads],
    )
    lead = None
    if choix != "Saisie manuelle":
        lead = leads[[f"{l['Client']} — {l['Entreprise']}" for l in leads].index(choix)]

    # La clé change avec le prospect choisi : les champs se pré-remplissent automatiquement
    k = choix
    c1, c2 = st.columns(2)
    with c1:
        offre_client = st.text_input("Destinataire", value=choix if lead else "",
                                     placeholder="Ex: Karim Mansouri — Tunis Tech SARL", key=f"dest_{k}")
        offre_montant = st.number_input("Montant proposé (DT)", min_value=0.0,
                                        value=float(lead["Budget_DT"]) if lead else 2400.0,
                                        step=50.000, format="%.3f", key=f"montant_{k}")
        phone = st.text_input("WhatsApp du destinataire (optionnel)",
                              value=lead["Telephone"] if lead else "",
                              placeholder="Ex: 20 123 456", key=f"tel_{k}")
    with c2:
        offre_delai = st.text_input("Délai estimé", value="7 jours ouvrables")
        type_texte = st.selectbox("Type de rédaction",
                                  ["Proposition commerciale structurée", "Message de relance poli"])
        langue = st.selectbox("Langue du message", LANGUES)

    offre_details = st.text_area(
        "Périmètre & livrables inclus",
        value=lead["Besoin"] if lead else "",
        placeholder="Ex: Connexion données, tableaux de bord interactifs, formation rapide et support...",
        key=f"details_{k}",
    )

    if st.button("Générer avec l'IA"):
        if not offre_details.strip():
            st.warning("Veuillez décrire le périmètre ou la demande.")
        else:
            with st.spinner("Rédaction en cours..."):
                prompt = (
                    f"Rédige en {langue}, ton professionnel et clair : {type_texte}.\n"
                    f"Client : {offre_client or 'Client'}\n"
                    f"Montant : {offre_montant:.3f} DT\n"
                    f"Délai : {offre_delai}\n"
                    f"Détails : {offre_details}\n"
                    "Utilise une mise en forme soignée, sans jargon inutile. "
                    "Si c'est un message de relance, reste court (max 120 mots)."
                )
                try:
                    st.session_state.crm_last_text = generate(prompt)
                except AIError as e:
                    st.error(str(e))

    texte = st.session_state.get("crm_last_text")
    if texte:
        st.markdown(texte)
        with st.expander("Copier le texte"):
            st.code(texte, language=None)
        link = whatsapp_link(phone, texte)
        if link:
            st.link_button("Envoyer par WhatsApp", link)
        else:
            st.caption("Ajoutez un numéro WhatsApp pour envoyer le message directement.")


# ------------------------------------------------------------------ Entrée
def render_crm():
    init_crm_state()

    st.title("🤝 Smart CRM & AI Sales Assistant")
    st.markdown("Qualifiez vos prospects, suivez votre pipeline en **DT** et préparez vos offres et relances.")

    tab1, tab2, tab3 = st.tabs([
        "📥 Nouveaux Prospects",
        "📊 Pipeline & Leads",
        "✉️ Générateur d'Offre & Relance",
    ])
    with tab1:
        render_new_lead_tab()
    with tab2:
        render_pipeline_tab()
    with tab3:
        render_offer_tab()import json
import re
from datetime import datetime
from urllib.parse import quote

import pandas as pd
import streamlit as st

from modules.ai_utils import AIError, generate, has_api_key

STATUTS = ["Nouveau", "Qualifié", "En discussion", "Gagné"]
LANGUES = ["Français", "Arabe", "Darija tunisienne (lettres latines)", "Anglais"]


# ------------------------------------------------------------------ Outils
def temperature(score):
    """Retourne l'étiquette de température selon le score (0-100)."""
    if score >= 70:
        return "🔥 Chaud"
    if score >= 40:
        return "🟡 Tiède"
    return "❄️ Froid"


def heuristic_score(budget, message):
    """Score de secours (sans IA) basé sur le budget et des mots-clés."""
    score = 30
    if budget >= 2000:
        score += 25
    elif budget >= 1000:
        score += 15
    elif budget >= 500:
        score += 8
    text = message.lower()
    if any(k in text for k in ["urgent", "rapidement", "asap", "demain", "cette semaine", "vite", "3ajel"]):
        score += 20
    if any(k in text for k in ["devis", "prix", "tarif", "commande", "acheter", "offre"]):
        score += 15
    return min(score, 100)


def analyze_lead(name, company, message, budget):
    """Analyse un message client. Renvoie (résumé, score, urgence)."""
    fallback = (message.strip(), heuristic_score(budget, message), "Moyenne")
    if not has_api_key():
        return fallback

    prompt = (
        "Tu es un assistant commercial B2B en Tunisie. Analyse ce prospect.\n"
        "Réponds UNIQUEMENT en JSON avec ces clés :\n"
        '- "resume" : 1 phrase claire sur le besoin principal\n'
        '- "score" : entier 0-100 (probabilité de conclure, selon budget, urgence, clarté du besoin)\n'
        '- "urgence" : "Haute", "Moyenne" ou "Faible"\n\n'
        f"Client : {name} ({company})\n"
        f"Budget annoncé : {budget:.3f} DT\n"
        f"Message : {message}"
    )
    try:
        raw = re.sub(r"```json|```", "", generate(prompt, json_mode=True)).strip()
        data = json.loads(raw)
        score = max(0, min(100, int(data.get("score", fallback[1]))))
        return (
            str(data.get("resume") or fallback[0]).strip(),
            score,
            str(data.get("urgence") or "Moyenne"),
        )
    except AIError as e:
        st.info(f"Prospect ajouté sans analyse IA : {e}")
        return fallback
    except Exception:
        st.info("Prospect ajouté avec un score estimé (réponse IA illisible).")
        return fallback


def whatsapp_link(phone, text):
    digits = re.sub(r"\D", "", phone or "")
    if not digits:
        return None
    if len(digits) == 8:  # numéro tunisien sans indicatif
        digits = "216" + digits
    return f"https://wa.me/{digits}?text={quote(text)}"


# ------------------------------------------------------------------ Données
def demo_leads():
    return [
        {"Date": "2026-12-01", "Client": "Karim Mansouri", "Entreprise": "Tunis Tech SARL",
         "Besoin": "Tableau de bord ventes & automatisation relances", "Budget_DT": 2400.0,
         "Statut": "Qualifié", "Score": 82, "Urgence": "Haute", "Telephone": "20123456"},
        {"Date": "2026-12-05", "Client": "Sonia Trabelsi", "Entreprise": "Medina Distribution",
         "Besoin": "Nettoyage base clients & requêtes SQL", "Budget_DT": 1650.0,
         "Statut": "En discussion", "Score": 64, "Urgence": "Moyenne", "Telephone": "98123456"},
        {"Date": "2026-12-07", "Client": "Youssef Gharbi", "Entreprise": "Carthage Logistics",
         "Besoin": "Suivi des livraisons et rapports hebdomadaires", "Budget_DT": 900.0,
         "Statut": "Nouveau", "Score": 38, "Urgence": "Faible", "Telephone": ""},
        {"Date": "2026-11-28", "Client": "Amel Ben Salah", "Entreprise": "Boutique Sidi Bou",
         "Besoin": "Catalogue produits et fiches e-commerce", "Budget_DT": 980.0,
         "Statut": "Gagné", "Score": 91, "Urgence": "Haute", "Telephone": "55123456"},
    ]


def init_crm_state():
    if "crm_leads" not in st.session_state:
        st.session_state.crm_leads = demo_leads()
    # Compatibilité avec d'anciens leads sans score
    for lead in st.session_state.crm_leads:
        lead.setdefault("Score", heuristic_score(lead.get("Budget_DT", 0), lead.get("Besoin", "")))
        lead.setdefault("Urgence", "Moyenne")
        lead.setdefault("Telephone", "")


# ------------------------------------------------------------------ Vues
def render_new_lead_tab():
    st.subheader("Analyser un message client avec l'IA")
    with st.form("crm_lead_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            client_name = st.text_input("Nom du Client / Contact", placeholder="Ex: Youssef Gharbi")
            company = st.text_input("Entreprise", placeholder="Ex: Carthage Logistics")
            phone = st.text_input("Téléphone / WhatsApp (optionnel)", placeholder="Ex: 20 123 456")
        with col2:
            budget_dt = st.number_input("Budget estimé (DT)", min_value=0.0, value=1500.000,
                                        step=100.000, format="%.3f")
            statut = st.selectbox("Statut initial", STATUTS)

        message = st.text_area("Message / Demande du client",
                               placeholder="Collez ici l'email ou le message du client...")
        submitted = st.form_submit_button("Analyser et ajouter au pipeline")

    if not submitted:
        return

    if not client_name.strip() or not message.strip():
        st.warning("Veuillez renseigner au moins le nom du client et son message.")
        return

    with st.spinner("Analyse du message par l'IA..."):
        resume, score, urgence = analyze_lead(client_name, company, message, budget_dt)

    st.session_state.crm_leads.append({
        "Date": datetime.now().strftime("%Y-%m-%d"),
        "Client": client_name.strip(),
        "Entreprise": company.strip() or "Non précisée",
        "Besoin": resume,
        "Budget_DT": float(budget_dt),
        "Statut": statut,
        "Score": score,
        "Urgence": urgence,
        "Telephone": phone.strip(),
    })
    st.success(f"Prospect « {client_name.strip()} » ajouté au pipeline.")
    r1, r2, r3 = st.columns(3)
    r1.metric("Score du lead", f"{score}/100")
    r2.metric("Température", temperature(score))
    r3.metric("Urgence", urgence)
    st.caption(f"Résumé IA : {resume}")


def render_kanban(leads):
    cols = st.columns(len(STATUTS))
    for col, statut in zip(cols, STATUTS):
        items = [(i, l) for i, l in enumerate(leads) if l["Statut"] == statut]
        total = sum(l["Budget_DT"] for _, l in items)
        with col:
            st.markdown(f"**{statut}** ({len(items)})")
            st.caption(f"{total:,.0f} DT".replace(",", " "))
            for i, lead in items:
                with st.container(border=True):
                    st.markdown(f"**{lead['Client']}**")
                    st.caption(lead["Entreprise"])
                    st.markdown(f"{temperature(lead['Score'])} · {lead['Score']}/100")
                    st.markdown(f"{lead['Budget_DT']:,.0f} DT".replace(",", " "))
                    new_statut = st.selectbox(
                        "Déplacer vers", STATUTS, index=STATUTS.index(statut),
                        key=f"move_{i}_{statut}", label_visibility="collapsed",
                    )
                    if new_statut != statut:
                        lead["Statut"] = new_statut
                        st.rerun()


def render_pipeline_tab():
    leads = st.session_state.crm_leads

    if not leads:
        st.info("Votre pipeline est vide. Ajoutez un prospect dans l'onglet « Nouveaux Prospects » "
                "ou chargez les données de démo.")
        if st.button("Charger les données de démo"):
            st.session_state.crm_leads = demo_leads()
            st.rerun()
        return

    df = pd.DataFrame(leads)
    total_pipeline = df["Budget_DT"].sum()
    nb_gagnes = int((df["Statut"] == "Gagné").sum())
    taux = (nb_gagnes / len(df)) * 100 if len(df) else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Prospects suivis", len(df))
    m2.metric("Prospects chauds 🔥", int((df["Score"] >= 70).sum()))
    m3.metric("Potentiel pipeline", f"{total_pipeline:,.0f} DT".replace(",", " "))
    m4.metric("Taux de conversion", f"{taux:.0f} %")

    vue = st.radio("Affichage", ["Kanban", "Tableau", "Graphiques"], horizontal=True,
                   label_visibility="collapsed")

    if vue == "Kanban":
        render_kanban(leads)

    elif vue == "Tableau":
        view = df.copy()
        view["Température"] = view["Score"].apply(temperature)
        st.dataframe(
            view[["Date", "Client", "Entreprise", "Besoin", "Budget_DT", "Statut", "Score", "Température"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Budget_DT": st.column_config.NumberColumn("Budget", format="%.3f DT"),
                "Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%d"),
            },
        )

    else:
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**Entonnoir : prospects par statut**")
            counts = df["Statut"].value_counts().reindex(STATUTS, fill_value=0)
            st.bar_chart(counts)
        with g2:
            st.markdown("**Valeur du pipeline par statut (DT)**")
            valeurs = df.groupby("Statut")["Budget_DT"].sum().reindex(STATUTS, fill_value=0)
            st.bar_chart(valeurs)

    st.divider()
    b1, b2, _ = st.columns([1, 1, 2])
    with b1:
        st.download_button(
            "Exporter le pipeline (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="bizpulse_pipeline_crm.csv",
            mime="text/csv",
        )
    with b2:
        if st.button("Recharger les données de démo"):
            st.session_state.crm_leads = demo_leads()
            st.rerun()


def render_offer_tab():
    st.subheader("Préparer une proposition commerciale & un message de relance")
    leads = st.session_state.crm_leads

    choix = st.selectbox(
        "Prospect du pipeline (optionnel)",
        ["Saisie manuelle"] + [f"{l['Client']} — {l['Entreprise']}" for l in leads],
    )
    lead = None
    if choix != "Saisie manuelle":
        lead = leads[[f"{l['Client']} — {l['Entreprise']}" for l in leads].index(choix)]

    # La clé change avec le prospect choisi : les champs se pré-remplissent automatiquement
    k = choix
    c1, c2 = st.columns(2)
    with c1:
        offre_client = st.text_input("Destinataire", value=choix if lead else "",
                                     placeholder="Ex: Karim Mansouri — Tunis Tech SARL", key=f"dest_{k}")
        offre_montant = st.number_input("Montant proposé (DT)", min_value=0.0,
                                        value=float(lead["Budget_DT"]) if lead else 2400.0,
                                        step=50.000, format="%.3f", key=f"montant_{k}")
        phone = st.text_input("WhatsApp du destinataire (optionnel)",
                              value=lead["Telephone"] if lead else "",
                              placeholder="Ex: 20 123 456", key=f"tel_{k}")
    with c2:
        offre_delai = st.text_input("Délai estimé", value="7 jours ouvrables")
        type_texte = st.selectbox("Type de rédaction",
                                  ["Proposition commerciale structurée", "Message de relance poli"])
        langue = st.selectbox("Langue du message", LANGUES)

    offre_details = st.text_area(
        "Périmètre & livrables inclus",
        value=lead["Besoin"] if lead else "",
        placeholder="Ex: Connexion données, tableaux de bord interactifs, formation rapide et support...",
        key=f"details_{k}",
    )

    if st.button("Générer avec l'IA"):
        if not offre_details.strip():
            st.warning("Veuillez décrire le périmètre ou la demande.")
        else:
            with st.spinner("Rédaction en cours..."):
                prompt = (
                    f"Rédige en {langue}, ton professionnel et clair : {type_texte}.\n"
                    f"Client : {offre_client or 'Client'}\n"
                    f"Montant : {offre_montant:.3f} DT\n"
                    f"Délai : {offre_delai}\n"
                    f"Détails : {offre_details}\n"
                    "Utilise une mise en forme soignée, sans jargon inutile. "
                    "Si c'est un message de relance, reste court (max 120 mots)."
                )
                try:
                    st.session_state.crm_last_text = generate(prompt)
                except AIError as e:
                    st.error(str(e))

    texte = st.session_state.get("crm_last_text")
    if texte:
        st.markdown(texte)
        with st.expander("Copier le texte"):
            st.code(texte, language=None)
        link = whatsapp_link(phone, texte)
        if link:
            st.link_button("Envoyer par WhatsApp", link)
        else:
            st.caption("Ajoutez un numéro WhatsApp pour envoyer le message directement.")


# ------------------------------------------------------------------ Entrée
def render_crm():
    init_crm_state()

    st.title("🤝 Smart CRM & AI Sales Assistant")
    st.markdown("Qualifiez vos prospects, suivez votre pipeline en **DT** et préparez vos offres et relances.")

    tab1, tab2, tab3 = st.tabs([
        "📥 Nouveaux Prospects",
        "📊 Pipeline & Leads",
        "✉️ Générateur d'Offre & Relance",
    ])
    with tab1:
        render_new_lead_tab()
    with tab2:
        render_pipeline_tab()
    with tab3:
        render_offer_tab()import json
import re
from datetime import datetime
from urllib.parse import quote

import pandas as pd
import streamlit as st

from modules.ai_utils import AIError, generate, has_api_key

STATUTS = ["Nouveau", "Qualifié", "En discussion", "Gagné"]
LANGUES = ["Français", "Arabe", "Darija tunisienne (lettres latines)", "Anglais"]


# ------------------------------------------------------------------ Outils
def temperature(score):
    """Retourne l'étiquette de température selon le score (0-100)."""
    if score >= 70:
        return "🔥 Chaud"
    if score >= 40:
        return "🟡 Tiède"
    return "❄️ Froid"


def heuristic_score(budget, message):
    """Score de secours (sans IA) basé sur le budget et des mots-clés."""
    score = 30
    if budget >= 2000:
        score += 25
    elif budget >= 1000:
        score += 15
    elif budget >= 500:
        score += 8
    text = message.lower()
    if any(k in text for k in ["urgent", "rapidement", "asap", "demain", "cette semaine", "vite", "3ajel"]):
        score += 20
    if any(k in text for k in ["devis", "prix", "tarif", "commande", "acheter", "offre"]):
        score += 15
    return min(score, 100)


def analyze_lead(name, company, message, budget):
    """Analyse un message client. Renvoie (résumé, score, urgence)."""
    fallback = (message.strip(), heuristic_score(budget, message), "Moyenne")
    if not has_api_key():
        return fallback

    prompt = (
        "Tu es un assistant commercial B2B en Tunisie. Analyse ce prospect.\n"
        "Réponds UNIQUEMENT en JSON avec ces clés :\n"
        '- "resume" : 1 phrase claire sur le besoin principal\n'
        '- "score" : entier 0-100 (probabilité de conclure, selon budget, urgence, clarté du besoin)\n'
        '- "urgence" : "Haute", "Moyenne" ou "Faible"\n\n'
        f"Client : {name} ({company})\n"
        f"Budget annoncé : {budget:.3f} DT\n"
        f"Message : {message}"
    )
    try:
        raw = re.sub(r"```json|```", "", generate(prompt, json_mode=True)).strip()
        data = json.loads(raw)
        score = max(0, min(100, int(data.get("score", fallback[1]))))
        return (
            str(data.get("resume") or fallback[0]).strip(),
            score,
            str(data.get("urgence") or "Moyenne"),
        )
    except AIError as e:
        st.info(f"Prospect ajouté sans analyse IA : {e}")
        return fallback
    except Exception:
        st.info("Prospect ajouté avec un score estimé (réponse IA illisible).")
        return fallback


def whatsapp_link(phone, text):
    digits = re.sub(r"\D", "", phone or "")
    if not digits:
        return None
    if len(digits) == 8:  # numéro tunisien sans indicatif
        digits = "216" + digits
    return f"https://wa.me/{digits}?text={quote(text)}"


# ------------------------------------------------------------------ Données
def demo_leads():
    return [
        {"Date": "2026-12-01", "Client": "Karim Mansouri", "Entreprise": "Tunis Tech SARL",
         "Besoin": "Tableau de bord ventes & automatisation relances", "Budget_DT": 2400.0,
         "Statut": "Qualifié", "Score": 82, "Urgence": "Haute", "Telephone": "20123456"},
        {"Date": "2026-12-05", "Client": "Sonia Trabelsi", "Entreprise": "Medina Distribution",
         "Besoin": "Nettoyage base clients & requêtes SQL", "Budget_DT": 1650.0,
         "Statut": "En discussion", "Score": 64, "Urgence": "Moyenne", "Telephone": "98123456"},
        {"Date": "2026-12-07", "Client": "Youssef Gharbi", "Entreprise": "Carthage Logistics",
         "Besoin": "Suivi des livraisons et rapports hebdomadaires", "Budget_DT": 900.0,
         "Statut": "Nouveau", "Score": 38, "Urgence": "Faible", "Telephone": ""},
        {"Date": "2026-11-28", "Client": "Amel Ben Salah", "Entreprise": "Boutique Sidi Bou",
         "Besoin": "Catalogue produits et fiches e-commerce", "Budget_DT": 980.0,
         "Statut": "Gagné", "Score": 91, "Urgence": "Haute", "Telephone": "55123456"},
    ]


def init_crm_state():
    if "crm_leads" not in st.session_state:
        st.session_state.crm_leads = demo_leads()
    # Compatibilité avec d'anciens leads sans score
    for lead in st.session_state.crm_leads:
        lead.setdefault("Score", heuristic_score(lead.get("Budget_DT", 0), lead.get("Besoin", "")))
        lead.setdefault("Urgence", "Moyenne")
        lead.setdefault("Telephone", "")


# ------------------------------------------------------------------ Vues
def render_new_lead_tab():
    st.subheader("Analyser un message client avec l'IA")
    with st.form("crm_lead_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            client_name = st.text_input("Nom du Client / Contact", placeholder="Ex: Youssef Gharbi")
            company = st.text_input("Entreprise", placeholder="Ex: Carthage Logistics")
            phone = st.text_input("Téléphone / WhatsApp (optionnel)", placeholder="Ex: 20 123 456")
        with col2:
            budget_dt = st.number_input("Budget estimé (DT)", min_value=0.0, value=1500.000,
                                        step=100.000, format="%.3f")
            statut = st.selectbox("Statut initial", STATUTS)

        message = st.text_area("Message / Demande du client",
                               placeholder="Collez ici l'email ou le message du client...")
        submitted = st.form_submit_button("Analyser et ajouter au pipeline")

    if not submitted:
        return

    if not client_name.strip() or not message.strip():
        st.warning("Veuillez renseigner au moins le nom du client et son message.")
        return

    with st.spinner("Analyse du message par l'IA..."):
        resume, score, urgence = analyze_lead(client_name, company, message, budget_dt)

    st.session_state.crm_leads.append({
        "Date": datetime.now().strftime("%Y-%m-%d"),
        "Client": client_name.strip(),
        "Entreprise": company.strip() or "Non précisée",
        "Besoin": resume,
        "Budget_DT": float(budget_dt),
        "Statut": statut,
        "Score": score,
        "Urgence": urgence,
        "Telephone": phone.strip(),
    })
    st.success(f"Prospect « {client_name.strip()} » ajouté au pipeline.")
    r1, r2, r3 = st.columns(3)
    r1.metric("Score du lead", f"{score}/100")
    r2.metric("Température", temperature(score))
    r3.metric("Urgence", urgence)
    st.caption(f"Résumé IA : {resume}")


def render_kanban(leads):
    cols = st.columns(len(STATUTS))
    for col, statut in zip(cols, STATUTS):
        items = [(i, l) for i, l in enumerate(leads) if l["Statut"] == statut]
        total = sum(l["Budget_DT"] for _, l in items)
        with col:
            st.markdown(f"**{statut}** ({len(items)})")
            st.caption(f"{total:,.0f} DT".replace(",", " "))
            for i, lead in items:
                with st.container(border=True):
                    st.markdown(f"**{lead['Client']}**")
                    st.caption(lead["Entreprise"])
                    st.markdown(f"{temperature(lead['Score'])} · {lead['Score']}/100")
                    st.markdown(f"{lead['Budget_DT']:,.0f} DT".replace(",", " "))
                    new_statut = st.selectbox(
                        "Déplacer vers", STATUTS, index=STATUTS.index(statut),
                        key=f"move_{i}_{statut}", label_visibility="collapsed",
                    )
                    if new_statut != statut:
                        lead["Statut"] = new_statut
                        st.rerun()


def render_pipeline_tab():
    leads = st.session_state.crm_leads

    if not leads:
        st.info("Votre pipeline est vide. Ajoutez un prospect dans l'onglet « Nouveaux Prospects » "
                "ou chargez les données de démo.")
        if st.button("Charger les données de démo"):
            st.session_state.crm_leads = demo_leads()
            st.rerun()
        return

    df = pd.DataFrame(leads)
    total_pipeline = df["Budget_DT"].sum()
    nb_gagnes = int((df["Statut"] == "Gagné").sum())
    taux = (nb_gagnes / len(df)) * 100 if len(df) else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Prospects suivis", len(df))
    m2.metric("Prospects chauds 🔥", int((df["Score"] >= 70).sum()))
    m3.metric("Potentiel pipeline", f"{total_pipeline:,.0f} DT".replace(",", " "))
    m4.metric("Taux de conversion", f"{taux:.0f} %")

    vue = st.radio("Affichage", ["Kanban", "Tableau", "Graphiques"], horizontal=True,
                   label_visibility="collapsed")

    if vue == "Kanban":
        render_kanban(leads)

    elif vue == "Tableau":
        view = df.copy()
        view["Température"] = view["Score"].apply(temperature)
        st.dataframe(
            view[["Date", "Client", "Entreprise", "Besoin", "Budget_DT", "Statut", "Score", "Température"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Budget_DT": st.column_config.NumberColumn("Budget", format="%.3f DT"),
                "Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%d"),
            },
        )

    else:
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**Entonnoir : prospects par statut**")
            counts = df["Statut"].value_counts().reindex(STATUTS, fill_value=0)
            st.bar_chart(counts)
        with g2:
            st.markdown("**Valeur du pipeline par statut (DT)**")
            valeurs = df.groupby("Statut")["Budget_DT"].sum().reindex(STATUTS, fill_value=0)
            st.bar_chart(valeurs)

    st.divider()
    b1, b2, _ = st.columns([1, 1, 2])
    with b1:
        st.download_button(
            "Exporter le pipeline (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="bizpulse_pipeline_crm.csv",
            mime="text/csv",
        )
    with b2:
        if st.button("Recharger les données de démo"):
            st.session_state.crm_leads = demo_leads()
            st.rerun()


def render_offer_tab():
    st.subheader("Préparer une proposition commerciale & un message de relance")
    leads = st.session_state.crm_leads

    choix = st.selectbox(
        "Prospect du pipeline (optionnel)",
        ["Saisie manuelle"] + [f"{l['Client']} — {l['Entreprise']}" for l in leads],
    )
    lead = None
    if choix != "Saisie manuelle":
        lead = leads[[f"{l['Client']} — {l['Entreprise']}" for l in leads].index(choix)]

    # La clé change avec le prospect choisi : les champs se pré-remplissent automatiquement
    k = choix
    c1, c2 = st.columns(2)
    with c1:
        offre_client = st.text_input("Destinataire", value=choix if lead else "",
                                     placeholder="Ex: Karim Mansouri — Tunis Tech SARL", key=f"dest_{k}")
        offre_montant = st.number_input("Montant proposé (DT)", min_value=0.0,
                                        value=float(lead["Budget_DT"]) if lead else 2400.0,
                                        step=50.000, format="%.3f", key=f"montant_{k}")
        phone = st.text_input("WhatsApp du destinataire (optionnel)",
                              value=lead["Telephone"] if lead else "",
                              placeholder="Ex: 20 123 456", key=f"tel_{k}")
    with c2:
        offre_delai = st.text_input("Délai estimé", value="7 jours ouvrables")
        type_texte = st.selectbox("Type de rédaction",
                                  ["Proposition commerciale structurée", "Message de relance poli"])
        langue = st.selectbox("Langue du message", LANGUES)

    offre_details = st.text_area(
        "Périmètre & livrables inclus",
        value=lead["Besoin"] if lead else "",
        placeholder="Ex: Connexion données, tableaux de bord interactifs, formation rapide et support...",
        key=f"details_{k}",
    )

    if st.button("Générer avec l'IA"):
        if not offre_details.strip():
            st.warning("Veuillez décrire le périmètre ou la demande.")
        else:
            with st.spinner("Rédaction en cours..."):
                prompt = (
                    f"Rédige en {langue}, ton professionnel et clair : {type_texte}.\n"
                    f"Client : {offre_client or 'Client'}\n"
                    f"Montant : {offre_montant:.3f} DT\n"
                    f"Délai : {offre_delai}\n"
                    f"Détails : {offre_details}\n"
                    "Utilise une mise en forme soignée, sans jargon inutile. "
                    "Si c'est un message de relance, reste court (max 120 mots)."
                )
                try:
                    st.session_state.crm_last_text = generate(prompt)
                except AIError as e:
                    st.error(str(e))

    texte = st.session_state.get("crm_last_text")
    if texte:
        st.markdown(texte)
        with st.expander("Copier le texte"):
            st.code(texte, language=None)
        link = whatsapp_link(phone, texte)
        if link:
            st.link_button("Envoyer par WhatsApp", link)
        else:
            st.caption("Ajoutez un numéro WhatsApp pour envoyer le message directement.")


# ------------------------------------------------------------------ Entrée
def render_crm():
    init_crm_state()

    st.title("🤝 Smart CRM & AI Sales Assistant")
    st.markdown("Qualifiez vos prospects, suivez votre pipeline en **DT** et préparez vos offres et relances.")

    tab1, tab2, tab3 = st.tabs([
        "📥 Nouveaux Prospects",
        "📊 Pipeline & Leads",
        "✉️ Générateur d'Offre & Relance",
    ])
    with tab1:
        render_new_lead_tab()
    with tab2:
        render_pipeline_tab()
    with tab3:
        render_offer_tab()
