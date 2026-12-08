import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
from google import genai

# ----------------- Database Setup -----------------
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT,
            company TEXT,
            message TEXT,
            sentiment TEXT,
            score TEXT,
            date TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quotations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT,
            service_details TEXT,
            amount REAL,
            date TEXT
        )
    """)
    conn.commit()
    conn.close()

# ----------------- AI Helper via Gemini -----------------
def get_gemini_client():
    # Ya9ra el clé men Streamlit Secrets wella mel environment variable bil aman
    api_key = st.secrets.get("GEMINI_API_KEY")
    return genai.Client(api_key=api_key)

def analyze_lead_with_ai(message):
    try:
        client = get_gemini_client()
        prompt = f"""
        Analyze this customer message for a commercial CRM:
        "{message}"
        
        Provide the output strictly in this format without markdown code blocks:
        Sentiment: [Positive / Neutral / Negative]
        Lead Score: [Hot / Warm / Cold]
        """
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Sentiment: Neutral\nLead Score: Warm (Error: {str(e)})"

def generate_quotation_text(client_name, service):
    try:
        client = get_gemini_client()
        prompt = f"Write a professional commercial quotation proposal in French for client {client_name} regarding the service/product: {service}. Keep it concise and punchy."
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Erreur de génération IA: {str(e)}"

# ----------------- UI Component -----------------
def render_crm():
    init_db()
    st.title("🤝 Smart CRM & AI Sales Assistant")
    st.write("Gérez vos prospects, analysez leurs intentions par IA et créez des devis instantanés.")

    tab1, tab2, tab3 = st.tabs(["📥 Nouveaux Prospects", "📊 Pipeline & Leads", "📄 Générateur de Devis"])

    # --- TAB 1: Add & Analyze Lead ---
    with tab1:
        st.subheader("Analyser un message client avec l'IA")
        with st.form("lead_form"):
            client_name = st.text_input("Nom du Client / Contact")
            company = st.text_input("Entreprise")
            message = st.text_area("Message / Demande du client")
            submitted = st.form_submit_button("Analyser et Enregistrer")

            if submitted and client_name and message:
                with st.spinner("Analyse par l'IA en cours..."):
                    ai_result = analyze_lead_with_ai(message)
                    
                    # Parse simple result
                    sentiment = "Neutral"
                    score = "Warm"
                    for line in ai_result.split("\n"):
                        if "Sentiment:" in line:
                            sentiment = line.replace("Sentiment:", "").strip()
                        if "Lead Score:" in line:
                            score = line.replace("Lead Score:", "").strip()

                    # Save to DB
                    conn = sqlite3.connect("database.db")
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO leads (client_name, company, message, sentiment, score, date) VALUES (?, ?, ?, ?, ?, ?)",
                        (client_name, company, message, sentiment, score, datetime.now().strftime("%Y-%m-%d %H:%M"))
                    )
                    conn.commit()
                    conn.close()

                    st.success("Lead analysé et enregistré avec succès !")
                    st.info(f"**Résultat IA:**\n\n{ai_result}")

    # --- TAB 2: View Leads Pipeline ---
    with tab2:
        st.subheader("Pipeline des Prospects")
        conn = sqlite3.connect("database.db")
        df_leads = pd.read_sql_query("SELECT * FROM leads ORDER BY id DESC", conn)
        conn.close()

        if not df_leads.empty:
            st.dataframe(df_leads, use_container_width=True)
        else:
            st.warning("Aucun prospect enregistré pour le moment.")

    # --- TAB 3: Quotation Generator ---
    with tab3:
        st.subheader("Générateur Automatique de Devis")
        with st.form("quote_form"):
            q_client = st.text_input("Nom du Client pour le Devis")
            q_service = st.text_area("Détails de la prestation / produits demandés")
            q_amount = st.number_input("Montant Estimé (TND / EUR)", min_value=0.0, step=10.0)
            q_submitted = st.form_submit_button("Générer la Proposition Commerciale")

            if q_submitted and q_client:
                with st.spinner("Rédaction du devis par l'IA..."):
                    proposal = generate_quotation_text(q_client, q_service)
                    
                    st.markdown("### 📋 Proposition Commerciale Générée")
                    st.markdown(proposal)
                    
                    # Save quotation
                    conn = sqlite3.connect("database.db")
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO quotations (client_name, service_details, amount, date) VALUES (?, ?, ?, ?)",
                        (q_client, q_service, q_amount, datetime.now().strftime("%Y-%m-%d"))
                    )
                    conn.commit()
                    conn.close()
