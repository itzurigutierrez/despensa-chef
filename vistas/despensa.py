from datetime import date, timedelta

import pandas as pd
import streamlit as st

import ui
ui.estilos()
from db import supabase_db

usuario = ui.usuario_actual()
ui.encabezado("Mi despensa", "Lo que tienes en casa y cuándo caduca.", "supabase")

try:
    despensa = supabase_db.listar_despensa(usuario["id"])
    ingredientes = supabase_db.listar_ingredientes()
except Exception as e:  # noqa: BLE001
    st.error(f"No se pudo leer Supabase: {e}")
    st.stop()


def _estado(fecha):
    if not fecha:
        return "Sin fecha"
    dias = (date.fromisoformat(fecha) - date.today()).days
    if dias < 0:
        return "Vencido"
    if dias <= 7:
        return "Caduca pronto"
    return "Bien"


# ---- LEER
if despensa:
    tabla = pd.DataFrame(despensa)
    tabla["estado"] = tabla["fecha_caducidad"].map(_estado)
    tabla = tabla[["nombre", "cantidad", "unidad", "fecha_caducidad", "estado"]]
    tabla.columns = ["Ingrediente", "Cantidad", "Unidad", "Caduca", "Estado"]
    st.dataframe(tabla, 	width="stretch", hide_index=True)
else:
    st.info("Tu despensa está vacía. Agrega tu primer ingrediente.")

tab_crear, tab_editar = st.tabs(["Agregar", "Editar o quitar"])

# ---- CREAR
with tab_crear:
    if not ingredientes:
        st.warning("Primero agrega ingredientes en la pantalla **Ingredientes**.")
    else:
        with st.form("agregar_despensa", clear_on_submit=True):
            ing = st.selectbox("Ingrediente", ingredientes, format_func=lambda i: f"{i['nombre']} ({i['unidad']})")
            c1, c2 = st.columns(2)
            cantidad = c1.number_input("Cantidad", min_value=0.0, value=1.0, step=0.5)
            caducidad = c2.date_input("Fecha de caducidad", value=date.today() + timedelta(days=7))
            if st.form_submit_button("Agregar a mi despensa"):
                if ui.intentar(supabase_db.agregar_a_despensa, usuario["id"], ing["id"], cantidad, caducidad, exito="Agregado ✅"):
                    st.rerun()

# ---- ACTUALIZAR / ELIMINAR
with tab_editar:
    if despensa:
        sel = st.selectbox(
            "Elige un registro", despensa, key="d_edit",
            format_func=lambda f: f"{f['nombre']} · {f['cantidad']} {f['unidad']}",
        )
        actual = date.fromisoformat(sel["fecha_caducidad"]) if sel.get("fecha_caducidad") else date.today()
        with st.form(f"editar_despensa_{sel['id']}"):
            c1, c2 = st.columns(2)
            nueva_cant = c1.number_input("Cantidad", min_value=0.0, value=float(sel["cantidad"]), step=0.5)
            nueva_cad = c2.date_input("Fecha de caducidad", value=actual)
            if st.form_submit_button("Guardar cambios"):
                if ui.intentar(supabase_db.actualizar_despensa, sel["id"], nueva_cant, nueva_cad, exito="Actualizado ✅"):
                    st.rerun()
        if st.button("🗑️ Quitar de mi despensa"):
            if ui.intentar(supabase_db.eliminar_de_despensa, sel["id"], exito="Eliminado"):
                st.rerun()
    else:
        st.info("Aún no hay nada que editar.")
