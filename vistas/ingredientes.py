import pandas as pd
import streamlit as st

import ui
ui.estilos()
from db import supabase_db

ui.encabezado("Catálogo de ingredientes", "Los ingredientes que puedes agregar a tu despensa.", "supabase")

try:
    ingredientes = supabase_db.listar_ingredientes()
except Exception as e:  # noqa: BLE001
    st.error(f"No se pudo leer Supabase: {e}")
    st.stop()

busqueda = st.text_input("Buscar ingrediente", placeholder="queso, tomate...")
visibles = [i for i in ingredientes if busqueda.lower() in i["nombre"].lower()] if busqueda else ingredientes
if visibles:
    tabla = pd.DataFrame(visibles)[["nombre", "categoria", "unidad"]]
    tabla.columns = ["Ingrediente", "Categoría", "Unidad"]
    st.dataframe(tabla, 	width="stretch", hide_index=True)
else:
    st.info("No hay ingredientes que mostrar.")

tab_crear, tab_editar = st.tabs(["Crear", "Editar o eliminar"])

# ---- CREAR
with tab_crear:
    with st.form("crear_ingrediente", clear_on_submit=True):
        nombre = st.text_input("Nombre")
        c1, c2 = st.columns(2)
        categoria = c1.text_input("Categoría", placeholder="lácteos, verduras, granos...")
        unidad = c2.text_input("Unidad", value="pieza", help="g, ml, pieza...")
        if st.form_submit_button("Crear ingrediente"):
            if not nombre.strip() or not unidad.strip():
                st.warning("El nombre y la unidad son obligatorios.")
            elif ui.intentar(supabase_db.crear_ingrediente, nombre, categoria, unidad, exito="Ingrediente creado"):
                st.rerun()

# ---- ACTUALIZAR / ELIMINAR
with tab_editar:
    if ingredientes:
        sel = st.selectbox("Elige un ingrediente", ingredientes, format_func=lambda i: i["nombre"], key="i_edit")
        with st.form(f"editar_ingrediente_{sel['id']}"):
            n = st.text_input("Nombre", value=sel["nombre"])
            c1, c2 = st.columns(2)
            c = c1.text_input("Categoría", value=sel.get("categoria") or "")
            u = c2.text_input("Unidad", value=sel["unidad"])
            if st.form_submit_button("Guardar cambios"):
                if ui.intentar(supabase_db.actualizar_ingrediente, sel["id"], n, c, u, exito="Ingrediente actualizado ✅"):
                    st.rerun()
        st.caption("Si el ingrediente está en alguna despensa, Supabase no permitirá eliminarlo.")
        if st.button("Eliminar ingrediente"):
            if ui.intentar(supabase_db.eliminar_ingrediente, sel["id"], exito="Ingrediente eliminado"):
                st.rerun()
