"""Appels Gemini centralisés : limite par session, délai anti-spam et messages d'erreur clairs."""

import os
import time

import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-2.5-flash"
MAX_AI_CALLS = 20        # nombre max de générations IA par session de navigation
MIN_DELAY_SECONDS = 3    # délai minimal entre deux appels IA


class AIError(Exception):
    """Erreur IA dont le message est déjà prêt à être affiché à l'utilisateur."""


def _api_key():
    try:
        key = st.secrets.get("GEMINI_API_KEY")
    except Exception:  # pas de fichier secrets.toml en local
        key = None
    return key or os.environ.get("GEMINI_API_KEY")


def has_api_key():
    return bool(_api_key())


@st.cache_resource
def _client(api_key):
    return genai.Client(api_key=api_key)


def friendly_error(error):
    msg = str(error).lower()
    if "429" in msg or "quota" in msg or "resource_exhausted" in msg or "rate" in msg:
        return ("Le service IA est très sollicité en ce moment (quota atteint). "
                "Réessayez dans quelques minutes.")
    if "503" in msg or "unavailable" in msg or "overloaded" in msg:
        return "Le modèle IA est momentanément surchargé. Réessayez dans un instant."
    if "api key" in msg or "api_key" in msg or "401" in msg or "403" in msg or "permission" in msg:
        return "La clé API de l'application est invalide ou désactivée. Contactez l'administrateur."
    if "timeout" in msg or "timed out" in msg or "connection" in msg:
        return "La connexion au service IA a échoué. Vérifiez votre réseau et réessayez."
    return "Une erreur est survenue avec le service IA. Réessayez dans un instant."


def generate(prompt, json_mode=False):
    """Appelle Gemini. Renvoie le texte, ou lève AIError avec un message lisible."""
    key = _api_key()
    if not key:
        raise AIError("Service IA non configuré : la clé GEMINI_API_KEY est absente des Secrets.")

    calls = st.session_state.get("ai_calls", 0)
    if calls >= MAX_AI_CALLS:
        raise AIError(f"Limite de {MAX_AI_CALLS} générations IA atteinte pour cette session. "
                      "Rechargez la page pour continuer, ou revenez plus tard.")

    now = time.time()
    if now - st.session_state.get("ai_last_call", 0) < MIN_DELAY_SECONDS:
        raise AIError("Veuillez patienter quelques secondes entre deux demandes IA.")

    st.session_state.ai_calls = calls + 1
    st.session_state.ai_last_call = now

    config = types.GenerateContentConfig(response_mime_type="application/json") if json_mode else None
    try:
        res = _client(key).models.generate_content(model=MODEL, contents=prompt, config=config)
    except Exception as e:
        raise AIError(friendly_error(e)) from e

    text = (res.text or "").strip()
    if not text:
        raise AIError("L'IA n'a pas renvoyé de réponse. Réessayez.")
    return text
