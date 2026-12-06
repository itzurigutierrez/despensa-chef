"""Lectura de las variables de configuración."""
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def obtener_secret(nombre: str, defecto=None):
    valor = os.getenv(nombre)
    if valor:
        return valor
    try:
        return st.secrets[nombre]
    except Exception:
        return defecto


def exigir_secret(nombre: str):
    valor = obtener_secret(nombre)
    if not valor:
        raise RuntimeError(f"Falta {nombre} en tu archivo .env")
    return valor


get_secret = obtener_secret