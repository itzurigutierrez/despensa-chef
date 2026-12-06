import pandas as pd
import streamlit as st

import ui
ui.estilos()
from db import supabase_db

ui.configurar("Usuarios", "👤")
ui.selector_usuario()
st.title("👤 Usuarios")
ui.etiqueta_supabase()

# ---- LEER
try:
    usuarios = supabase_db.listar_usuarios()
except Exception as e:  # noqa: BLE001
    st.error(f"No se pudo leer Supabase: {e}")
    st.stop()

if usuarios:
    st.dataframe(pd.DataFrame(usuarios), 	width="stretch", hide_index=True)
else:
    st.info("Todavía no hay usuarios.")

tab_crear, tab_editar = st.tabs(["Crear", "Editar / Eliminar"])

# ---- CREAR
with tab_crear:
    with st.form("crear_usuario", clear_on_submit=True):
        nombre = st.text_input("Nombre")
        correo = st.text_input("Correo")
        if st.form_submit_button("Crear usuario"):
            if not nombre.strip() or not correo.strip():
                st.warning("Escribe nombre y correo.")
            elif ui.intentar(supabase_db.crear_usuario, nombre, correo, exito="Usuario creado"):
                st.rerun()

with tab_editar:
    if usuarios:
        sel = st.selectbox("Elige un usuario", usuarios, format_func=lambda u: f"{u['id']} · {u['nombre']}", key="u_edit")
        with st.form("editar_usuario"):
            nuevo_nombre = st.text_input("Nombre", value=sel["nombre"])
            nuevo_correo = st.text_input("Correo", value=sel["correo"])
            if st.form_submit_button("Actualizar"):
                if ui.intentar(supabase_db.actualizar_usuario, sel["id"], nuevo_nombre, nuevo_correo, exito="Usuario actualizado"):
                    st.rerun()
        st.warning("Eliminar un usuario también borra su despensa.")
        if st.button("Eliminar usuario"):
            if ui.intentar(supabase_db.eliminar_usuario, sel["id"], exito="Usuario eliminado"):
                st.rerun()
