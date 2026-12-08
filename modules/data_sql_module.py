import streamlit as st
import pandas as pd
from google import genai
import os

def get_gemini_client():
    api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

def render_data_sql():
    st.title("📊 Smart Data Cleaner & SQL Assistant")
    st.markdown("Nettoyez vos fichiers CSV/Excel et générez des requêtes SQL en langage naturel.")

    tab1, tab2 = st.tabs(["🧹 Nettoyage CSV / Excel", "🗄️ Générateur SQL IA"])

    with tab1:
        uploaded_file = st.file_uploader("Importez un fichier (CSV ou Excel)", type=["csv", "xlsx"])
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith(".csv"):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)

                st.subheader("Aperçu des données brutes")
                col1, col2, col3 = st.columns(3)
                col1.metric("Lignes", df.shape[0])
                col2.metric("Colonnes", df.shape[1])
                col3.metric("Doublons détectés", int(df.duplicated().sum()))

                st.dataframe(df.head(10), use_container_width=True)

                st.subheader("Options de nettoyage automatique")
                drop_dups = st.checkbox("Supprimer les lignes en double", value=True)
                trim_spaces = st.checkbox("Nettoyer les espaces inutiles (texte)", value=True)
                fill_na = st.selectbox(
                    "Gestion des valeurs manquantes",
                    ["Garder tel quel", "Supprimer les lignes vides", "Remplacer par 'N/A' / 0"]
                )

                if st.button("Lancer le nettoyage"):
                    df_clean = df.copy()
                    if drop_dups:
                        df_clean = df_clean.drop_duplicates()
                    if trim_spaces:
                        for col in df_clean.select_dtypes(include=["object"]).columns:
                            df_clean[col] = df_clean[col].astype(str).str.strip()
                    if fill_na == "Supprimer les lignes vides":
                        df_clean = df_clean.dropna()
                    elif fill_na == "Remplacer par 'N/A' / 0":
                        for col in df_clean.columns:
                            if pd.api.types.is_numeric_dtype(df_clean[col]):
                                df_clean[col] = df_clean[col].fillna(0)
                            else:
                                df_clean[col] = df_clean[col].fillna("N/A")

                    st.success(f"Nettoyage terminé ! {len(df_clean)} lignes conservées.")
                    st.dataframe(df_clean.head(10), use_container_width=True)

                    csv_data = df_clean.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        label="📥 Télécharger le fichier nettoyé (CSV)",
                        data=csv_data,
                        file_name=f"clean_{uploaded_file.name.rsplit('.', 1)[0]}.csv",
                        mime="text/csv"
                    )
            except Exception as e:
                st.error(f"Erreur lors de la lecture du fichier : {e}")

    with tab2:
        st.subheader("Traduire votre demande en requête SQL")
        schema_input = st.text_area(
            "Structure de vos tables (ex: clients(id, nom, ville), ventes(id, client_id, montant, date_vente))",
            value="clients(id, nom, email, ville)\ncommandes(id, client_id, montant_total, statut, date_commande)",
            height=100
        )
        question = st.text_input(
            "Que voulez-vous extraire ?",
            placeholder="Ex: Donne-moi le top 5 des clients qui ont dépensé le plus ce mois-ci"
        )
        dialect = st.selectbox("Dialecte SQL", ["PostgreSQL", "MySQL", "SQL Server", "SQLite"])

        if st.button("Générer la requête SQL"):
            client = get_gemini_client()
            if not client:
                st.error("Clé GEMINI_API_KEY manquante dans les Secrets Streamlit.")
            elif not question.strip():
                st.warning("Veuillez saisir votre question.")
            else:
                with st.spinner("Génération de la requête SQL..."):
                    prompt = (
                        f"Tu es un expert Data Engineer. Génère uniquement une requête {dialect} propre et optimisée "
                        f"basée sur ce schéma :\n{schema_input}\n\n"
                        f"Demande : {question}\n\n"
                        "Donne la requête SQL dans un bloc ```sql``` puis une brève explication en 2 lignes maximum."
                    )
                    try:
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt
                        )
                        st.markdown(response.text)
                    except Exception as e:
                        st.error(f"Erreur API Gemini : {e}")
