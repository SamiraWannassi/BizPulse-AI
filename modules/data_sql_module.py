import io
import json
import os
import re
import unicodedata
import warnings

import numpy as np
import pandas as pd
import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-2.5-flash"

PHONE_HINTS = ("tel", "phone", "mobile", "gsm", "whatsapp", "portable")
AMOUNT_HINTS = ("montant", "prix", "budget", "total", "tarif", "cout", "coût", "salaire", "amount", "price")
AMOUNT_EXACT = ("dt", "tnd")

DATE_RE = r"\d{1,4}[/\-.]\d{1,2}[/\-.]\d{1,4}"
AMOUNT_RE = re.compile(r"^\s*-?\d[\d\s\u00a0.,]*\s*(dt|tnd|dinars?)?\s*$", re.IGNORECASE)
CURRENCY_RE = re.compile(r"(dt|tnd|dinars?)\s*$", re.IGNORECASE)

DEFAULT_SCHEMA = "clients(id, nom, email, ville)\ncommandes(id, client_id, montant_total, statut, date_commande)"


# ------------------------------------------------------------------ Outils généraux
def get_gemini_client():
    api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)


@st.cache_data(show_spinner=False, ttl=1800)  # les fichiers importés sont retirés du cache après 30 min
def load_file(data: bytes, filename: str) -> pd.DataFrame:
    if filename.lower().endswith(".csv"):
        try:
            return pd.read_csv(io.BytesIO(data), sep=None, engine="python", encoding="utf-8")
        except UnicodeDecodeError:
            return pd.read_csv(io.BytesIO(data), sep=None, engine="python", encoding="latin-1")
    return pd.read_excel(io.BytesIO(data))


def sample_df():
    """Petit fichier "sale" pour tester l'outil sans importer de données."""
    return pd.DataFrame({
        "Nom": ["Karim Mansouri", " Sonia Trabelsi", "Karim Mansouri", "Amel Ben Salah ",
                "Youssef  Gharbi", "Mehdi Jlassi", None],
        "Téléphone": ["20123456", "+216 98 123 456", "20123456", "0021655123456",
                      "71 234 567", "52 987 654", "99 111 222"],
        "Date commande": ["01/12/2026", "2026-12-05", "01/12/2026", "07-12-2026",
                          "28/11/2026", "03/12/2026", "05/12/2026"],
        "Montant": ["1 250,500 DT", "980 DT", "1 250,500 DT", "2400.000 TND",
                    "450,750 DT", None, "1 650 DT"],
        "Ville": ["Tunis", "sfax ", "Tunis", "Sousse", "Tunis", " Nabeul", "Sfax"],
    })


def normalize_col_name(name):
    text = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return text or "col"


def name_has(name, hints, exact=()):
    n = str(name).lower()
    tokens = re.split(r"[^a-z0-9]+", n)
    return any(h in n for h in hints) or any(t in exact for t in tokens)


# ------------------------------------------------------------------ Téléphones tunisiens
def _phone_digits(value):
    if pd.isna(value):
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    digits = re.sub(r"\D", "", str(value))
    if digits.startswith("00216"):
        digits = digits[5:]
    elif digits.startswith("216") and len(digits) == 11:
        digits = digits[3:]
    return digits


def normalize_phone(value):
    digits = _phone_digits(value)
    if len(digits) == 8:
        return f"+216 {digits[:2]} {digits[2:5]} {digits[5:]}"
    return value


def looks_like_phone(series, has_hint):
    values = series.dropna().head(200)
    if values.empty:
        return False
    ok = 0
    for v in values:
        d = _phone_digits(v)
        if len(d) == 8 and d[0] in "2345679":
            ok += 1
    return ok / len(values) >= (0.5 if has_hint else 0.8)


# ------------------------------------------------------------------ Dates & montants
def parse_dates(series):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return pd.to_datetime(series, errors="coerce", dayfirst=True, format="mixed")
        except (TypeError, ValueError):
            return pd.to_datetime(series, errors="coerce", dayfirst=True)


def to_number(value):
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    text = re.sub(r"(?i)(dt|tnd|dinars?)", "", str(value))
    text = re.sub(r"[\s\u00a0]", "", text)
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        text = text.replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return np.nan


# ------------------------------------------------------------------ Détection automatique
def detect_columns(df):
    phones, dates, amounts = [], [], []
    for col in df.columns:
        s = df[col]
        if pd.api.types.is_bool_dtype(s) or pd.api.types.is_datetime64_any_dtype(s):
            continue

        is_text = s.dtype == object or pd.api.types.is_string_dtype(s)
        is_num = pd.api.types.is_numeric_dtype(s)

        # Téléphone
        if (is_text or is_num) and looks_like_phone(s, name_has(col, PHONE_HINTS)):
            phones.append(col)
            continue
        if not is_text:
            continue

        sample = s.dropna().astype(str).head(200)
        if sample.empty:
            continue

        # Date
        if sample.str.contains(DATE_RE, regex=True).mean() >= 0.8 and parse_dates(sample).notna().mean() >= 0.8:
            dates.append(col)
            continue

        # Montant en DT
        match_rate = sample.map(lambda v: bool(AMOUNT_RE.match(v))).mean()
        has_currency = sample.map(lambda v: bool(CURRENCY_RE.search(v))).mean() >= 0.3
        if match_rate >= 0.8 and (name_has(col, AMOUNT_HINTS, AMOUNT_EXACT) or has_currency):
            amounts.append(col)

    return {"phones": phones, "dates": dates, "amounts": amounts}


# ------------------------------------------------------------------ Nettoyage
def clean_dataframe(df, opts):
    out = df.copy()
    rep = {"lignes_avant": len(df), "nulls_avant": int(df.isna().sum().sum()), "actions": []}

    # 1) Espaces inutiles
    if opts["trim"]:
        changed = 0
        for col in out.columns:
            if out[col].dtype == object:
                before = out[col]
                after = before.map(lambda v: re.sub(r"\s+", " ", v.strip()) if isinstance(v, str) else v)
                changed += sum(1 for a, b in zip(before, after) if isinstance(a, str) and a != b)
                out[col] = after.replace("", np.nan)
        rep["espaces"] = changed
        rep["actions"].append(f"{changed} cellule(s) de texte nettoyée(s) (espaces)")

    # 2) Téléphones
    if opts["phones"]:
        changed = invalid = 0
        for col in opts["phones"]:
            before = out[col].astype(object)
            after = before.map(normalize_phone)
            changed += sum(1 for a, b in zip(before, after) if pd.notna(a) and str(a) != str(b))
            invalid += int(sum(1 for b in after if pd.notna(b) and not str(b).startswith("+216")))
            out[col] = after
        rep["actions"].append(f"{changed} numéro(s) mis au format +216 XX XXX XXX")
        if invalid:
            rep["actions"].append(f"{invalid} numéro(s) non reconnu(s), laissé(s) tel quel")

    # 3) Dates
    if opts["dates"]:
        converted = 0
        for col in opts["dates"]:
            before = out[col].astype(object)
            parsed = parse_dates(before)
            mask = parsed.notna()
            after = before.copy()
            after[mask] = parsed[mask].dt.strftime("%Y-%m-%d")
            converted += int((after.astype(str) != before.astype(str))[mask].sum())
            out[col] = after
        rep["actions"].append(f"{converted} date(s) converties en AAAA-MM-JJ")

    # 4) Montants
    if opts["amounts"]:
        converted = 0
        for col in opts["amounts"]:
            before = out[col]
            out[col] = before.map(to_number)
            converted += int(before.notna().sum())
        rep["actions"].append(f"{converted} montant(s) convertis en nombres (DT/TND retiré)")

    # 5) Doublons (après normalisation, pour mieux les détecter)
    if opts["dups"]:
        n = len(out)
        out = out.drop_duplicates()
        rep["doublons"] = n - len(out)
        rep["actions"].append(f"{n - len(out)} doublon(s) supprimé(s)")

    # 6) Valeurs manquantes
    if opts["fill_na"] == "Supprimer les lignes vides":
        n = len(out)
        out = out.dropna()
        rep["actions"].append(f"{n - len(out)} ligne(s) avec valeurs vides supprimée(s)")
    elif opts["fill_na"] == "Remplacer par 'N/A' / 0":
        for col in out.columns:
            if pd.api.types.is_numeric_dtype(out[col]):
                out[col] = out[col].fillna(0)
            else:
                out[col] = out[col].fillna("N/A")
        rep["actions"].append("Valeurs vides remplacées (0 pour les nombres, 'N/A' pour le texte)")

    # 7) Noms de colonnes
    if opts["rename"]:
        out.columns = [normalize_col_name(c) for c in out.columns]
        rep["actions"].append("Noms de colonnes standardisés (minuscules, sans accents)")

    rep["lignes_apres"] = len(out)
    rep["nulls_apres"] = int(out.isna().sum().sum())
    return out.reset_index(drop=True), rep


def excel_bytes(df):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Données nettoyées")
    return buffer.getvalue()


# ------------------------------------------------------------------ Onglet 1 : nettoyage
def render_cleaning_tab():
    uploaded = st.file_uploader("Importez un fichier (CSV ou Excel)", type=["csv", "xlsx"])

    df, filename = None, None
    if uploaded is not None:
        st.session_state.pop("data_demo", None)
        try:
            df = load_file(uploaded.getvalue(), uploaded.name)
            filename = uploaded.name
        except Exception as e:
            st.error(f"Erreur lors de la lecture du fichier : {e}")
            return
    elif st.session_state.get("data_demo"):
        df, filename = sample_df(), "exemple_clients.csv"
        st.caption("Vous utilisez un fichier d'exemple. Importez le vôtre pour le remplacer.")
    else:
        st.info("Aucun fichier importé. Importez un CSV ou un Excel, ou testez l'outil avec un exemple "
                "(numéros tunisiens, dates mélangées, montants en DT, doublons).")
        if st.button("Charger un fichier d'exemple"):
            st.session_state.data_demo = True
            st.rerun()
        return

    file_key = f"{filename}-{df.shape[0]}-{df.shape[1]}"

    # Mémorise les colonnes pour l'onglet SQL
    st.session_state.data_cols = [normalize_col_name(c) for c in df.columns]
    st.session_state.data_table = normalize_col_name(filename.rsplit(".", 1)[0])

    st.subheader("Aperçu des données brutes")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Lignes", df.shape[0])
    c2.metric("Colonnes", df.shape[1])
    c3.metric("Doublons détectés", int(df.duplicated().sum()))
    c4.metric("Valeurs vides", int(df.isna().sum().sum()))
    st.dataframe(df.head(10), use_container_width=True)

    detected = detect_columns(df)

    st.subheader("Options de nettoyage automatique")
    o1, o2 = st.columns(2)
    with o1:
        drop_dups = st.checkbox("Supprimer les lignes en double", value=True)
        trim_spaces = st.checkbox("Nettoyer les espaces inutiles (texte)", value=True)
        fix_phones = st.checkbox("Normaliser les numéros tunisiens (+216)", value=bool(detected["phones"]))
        fix_dates = st.checkbox("Convertir les dates en AAAA-MM-JJ", value=bool(detected["dates"]))
    with o2:
        fix_amounts = st.checkbox("Convertir les montants DT/TND en nombres", value=bool(detected["amounts"]))
        rename_cols = st.checkbox("Standardiser les noms de colonnes", value=False)
        fill_na = st.selectbox(
            "Gestion des valeurs manquantes",
            ["Garder tel quel", "Supprimer les lignes vides", "Remplacer par 'N/A' / 0"],
        )

    with st.expander("Colonnes détectées automatiquement (modifiable)"):
        all_cols = list(df.columns)
        phone_cols = st.multiselect("Colonnes téléphone", all_cols, default=detected["phones"], key=f"ph_{file_key}")
        date_cols = st.multiselect("Colonnes date", all_cols, default=detected["dates"], key=f"dt_{file_key}")
        amount_cols = st.multiselect("Colonnes montant", all_cols, default=detected["amounts"], key=f"am_{file_key}")

    if st.button("Lancer le nettoyage"):
        opts = {
            "dups": drop_dups,
            "trim": trim_spaces,
            "phones": phone_cols if fix_phones else [],
            "dates": date_cols if fix_dates else [],
            "amounts": amount_cols if fix_amounts else [],
            "rename": rename_cols,
            "fill_na": fill_na,
        }
        try:
            df_clean, rep = clean_dataframe(df, opts)
            st.session_state.data_result = {"key": file_key, "df_before": df, "df_after": df_clean,
                                            "rep": rep, "filename": filename}
        except Exception as e:
            st.error(f"Erreur pendant le nettoyage : {e}")

    result = st.session_state.get("data_result")
    if not result or result["key"] != file_key:
        return

    rep, df_after, df_before = result["rep"], result["df_after"], result["df_before"]

    st.success(f"Nettoyage terminé : {rep['lignes_apres']} lignes conservées sur {rep['lignes_avant']}.")

    r1, r2, r3 = st.columns(3)
    r1.metric("Lignes", rep["lignes_apres"], delta=rep["lignes_apres"] - rep["lignes_avant"])
    r2.metric("Valeurs vides", rep["nulls_apres"], delta=rep["nulls_apres"] - rep["nulls_avant"],
              delta_color="inverse")
    r3.metric("Corrections appliquées", len(rep["actions"]))

    st.markdown("**Rapport de nettoyage**")
    for action in rep["actions"]:
        st.markdown(f"- {action}")

    b, a = st.columns(2)
    with b:
        st.markdown("**Avant**")
        st.dataframe(df_before.head(10), use_container_width=True)
    with a:
        st.markdown("**Après**")
        st.dataframe(df_after.head(10), use_container_width=True)

    base = result["filename"].rsplit(".", 1)[0]
    d1, d2, _ = st.columns([1, 1, 2])
    with d1:
        st.download_button(
            "Télécharger en CSV",
            data=df_after.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"clean_{base}.csv",
            mime="text/csv",
        )
    with d2:
        try:
            st.download_button(
                "Télécharger en Excel",
                data=excel_bytes(df_after),
                file_name=f"clean_{base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        except ImportError:
            st.caption("Export Excel indisponible : ajoutez `openpyxl` à requirements.txt.")


# ------------------------------------------------------------------ Onglet 2 : SQL
def parse_sql_response(text):
    raw = re.sub(r"^```json|```$", "", (text or "").strip(), flags=re.MULTILINE).strip()
    try:
        data = json.loads(raw)
        return (str(data.get("sql", "")).strip(),
                str(data.get("explication", "")).strip(),
                str(data.get("attention", "")).strip())
    except Exception:
        match = re.search(r"```sql\s*(.*?)```", text or "", re.DOTALL)
        sql = match.group(1).strip() if match else (text or "").strip()
        return sql, "", ""


def use_file_schema():
    cols = st.session_state.get("data_cols", [])
    table = st.session_state.get("data_table", "donnees")
    st.session_state.sql_schema = f"{table}({', '.join(cols)})"


def render_sql_tab():
    st.subheader("Traduire votre demande en requête SQL")

    if "sql_schema" not in st.session_state:
        st.session_state.sql_schema = DEFAULT_SCHEMA

    if st.session_state.get("data_cols"):
        st.button("Utiliser les colonnes du fichier importé", on_click=use_file_schema)

    schema_input = st.text_area(
        "Structure de vos tables (ex: clients(id, nom, ville), ventes(id, client_id, montant, date_vente))",
        key="sql_schema",
        height=100,
    )
    question = st.text_input(
        "Que voulez-vous extraire ?",
        placeholder="Ex: Donne-moi le top 5 des clients qui ont dépensé le plus ce mois-ci",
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
                    f"Tu es un expert Data Engineer. Écris une requête {dialect} propre et optimisée "
                    f"basée uniquement sur ce schéma :\n{schema_input}\n\n"
                    f"Demande : {question}\n\n"
                    "Réponds UNIQUEMENT en JSON avec ces clés :\n"
                    '- "sql" : la requête complète\n'
                    '- "explication" : 2 à 4 phrases en français simple qui expliquent ce que fait la requête, étape par étape\n'
                    '- "attention" : un point de vigilance si nécessaire (hypothèse faite, colonne manquante), sinon chaîne vide'
                )
                try:
                    res = client.models.generate_content(
                        model=MODEL,
                        contents=prompt,
                        config=types.GenerateContentConfig(response_mime_type="application/json"),
                    )
                    sql, explication, attention = parse_sql_response(res.text)
                    st.session_state.sql_last = {"question": question.strip(), "sql": sql,
                                                 "explication": explication, "attention": attention,
                                                 "dialect": dialect}
                    history = st.session_state.get("sql_history", [])
                    history.insert(0, st.session_state.sql_last)
                    st.session_state.sql_history = history[:5]
                except Exception as e:
                    st.error(f"Erreur API Gemini : {e}")

    last = st.session_state.get("sql_last")
    if last:
        st.markdown("**Requête générée**")
        st.code(last["sql"], language="sql")
        if re.search(r"\b(drop|delete|update|truncate|alter|insert)\b", last["sql"], re.IGNORECASE):
            st.warning("Cette requête modifie ou supprime des données. Testez-la sur une copie avant de l'exécuter.")
        if last["explication"]:
            st.markdown("**Explication**")
            st.write(last["explication"])
        if last["attention"]:
            st.info(f"À vérifier : {last['attention']}")

    history = st.session_state.get("sql_history", [])
    if len(history) > 1:
        with st.expander("Historique des dernières requêtes"):
            for item in history[1:]:
                st.markdown(f"**{item['question']}** ({item['dialect']})")
                st.code(item["sql"], language="sql")


# ------------------------------------------------------------------ Entrée
def render_data_sql():
    st.title("📊 Smart Data Cleaner & SQL Assistant")
    st.markdown("Nettoyez vos fichiers CSV/Excel et générez des requêtes SQL en langage naturel.")

    tab1, tab2 = st.tabs(["🧹 Nettoyage CSV / Excel", "🗄️ Générateur SQL IA"])
    with tab1:
        render_cleaning_tab()
    with tab2:
        render_sql_tab()
