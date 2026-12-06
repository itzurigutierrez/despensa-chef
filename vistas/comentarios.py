import html

import streamlit as st

import ui
from db import mongo_db

usuario = ui.usuario_actual()
ui.encabezado("Comentarios y calificaciones", "Cuéntale a la comunidad qué tal te salió.", "mongo")

try:
    recetas = mongo_db.listar_recetas(usuario_id=usuario["id"])
except Exception as e:  # noqa: BLE001
    st.error(f"No se pudo conectar a MongoDB: {e}", icon=":material/error:")
    st.stop()

if not recetas:
    st.info("Aún no hay recetas.", icon=":material/menu_book:")
    st.stop()

receta = st.selectbox(":material/menu_book: Receta", recetas, format_func=lambda r: r["nombre"])
comentarios = mongo_db.listar_comentarios(receta["_id"])


@st.fragment(run_every="15s")
def resumen(receta_id):
    """Promedio y gráfica de estrellas; se actualiza cada 15 segundos."""
    promedio, total = mongo_db.promedio_calificacion(receta_id)
    datos = mongo_db.listar_comentarios(receta_id)
    izq, der = st.columns([1, 2], vertical_alignment="center")
    with izq:
        st.metric(":material/star: Calificación promedio", f"{promedio} / 5" if total else "—")
        st.caption(ui.texto_calificaciones(total) if total else "Sin calificaciones todavía")
    with der:
        filas = ""
        for n in range(5, 0, -1):
            cuantos = sum(1 for c in datos if int(c["calificacion"]) == n)
            ancho = 100 * cuantos / len(datos) if datos else 0
            filas += (
                '<div style="display:flex;align-items:center;gap:.6rem;margin:.3rem 0">'
                f'<span class="estrellas" style="width:2.2rem">{n} ★</span>'
                '<div style="flex:1;background:#EFE8DC;border-radius:99px;height:.75rem">'
                f'<div style="width:{ancho}%;background:#D48C70;border-radius:99px;height:100%"></div></div>'
                f'<span style="width:1.5rem">{cuantos}</span></div>'
            )
        st.markdown(filas, unsafe_allow_html=True)


resumen(receta["_id"])

tab_ver, tab_crear, tab_editar = st.tabs(
    [":material/forum: Comentarios", ":material/add_comment: Comentar", ":material/edit: Editar o eliminar"]
)

# ---- LEER
@st.fragment(run_every="15s")
def lista(receta_id):
    datos = mongo_db.listar_comentarios(receta_id)
    if not datos:
        st.info("Esta receta aún no tiene comentarios. ¡Sé la primera persona!", icon=":material/chat_bubble:")
    for c in datos:
        with ui.tarjeta(f"com_{c['_id']}"):
            estrellas = "★" * c["calificacion"] + "☆" * (5 - c["calificacion"])
            st.markdown(
                f"**{html.escape(c.get('usuario_nombre', 'Anónimo'))}** · "
                f'<span class="estrellas">{estrellas}</span> · {c["fecha"]:%d/%m/%Y}',
                unsafe_allow_html=True,
            )
            st.write(c["texto"])


with tab_ver:
    lista(receta["_id"])

# ---- CREAR
with tab_crear:
    with st.form("crear_comentario", clear_on_submit=True):
        calif = st.slider(":material/star: Calificación", 1, 5, 5)
        texto = st.text_area(":material/edit_note: Tu comentario")
        if st.form_submit_button("Publicar", icon=":material/send:"):
            if not texto.strip():
                st.warning("Escribe un comentario.", icon=":material/warning:")
            elif ui.intentar(mongo_db.crear_comentario, receta["_id"], usuario["id"], usuario["nombre"], texto, calif, exito="Comentario publicado"):
                st.rerun()

# ---- ACTUALIZAR / ELIMINAR
with tab_editar:
    propios = [c for c in comentarios if c.get("usuario_id") == usuario["id"]]
    if not propios:
        st.info("Aquí podrás editar o eliminar tus propios comentarios en esta receta.", icon=":material/info:")
    else:
        sel = st.selectbox("Elige un comentario tuyo", propios, key="c_edit", format_func=lambda c: c["texto"][:50])
        with st.form(f"editar_comentario_{sel['_id']}"):
            nueva_calif = st.slider(":material/star: Calificación", 1, 5, int(sel["calificacion"]))
            nuevo_texto = st.text_area("Comentario", value=sel["texto"])
            if st.form_submit_button("Guardar cambios", icon=":material/save:"):
                if ui.intentar(mongo_db.actualizar_comentario, sel["_id"], nuevo_texto, nueva_calif, exito="Comentario actualizado"):
                    st.rerun()
        if st.button("Eliminar comentario", icon=":material/delete:"):
            if ui.intentar(mongo_db.eliminar_comentario, sel["_id"], exito="Comentario eliminado"):
                st.rerun()