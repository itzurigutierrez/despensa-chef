import streamlit as st

import ui
from db import mongo_db

usuario = ui.usuario_actual()
ui.encabezado("Recetario", "Explora, crea y edita recetas.", "mongo")

try:
    etiquetas = mongo_db.etiquetas_disponibles(usuario["id"])
except Exception as e:  # noqa: BLE001
    st.error(f"No se pudo conectar a MongoDB: {e}")
    st.stop()

tab_ver, tab_crear, tab_editar = st.tabs(
    [":material/menu_book: Recetario", ":material/add: Nueva receta", ":material/edit: Editar o eliminar"]
)


def _formulario(clave, valores=None):
    v = valores or {}
    nombre = st.text_input("Nombre", value=v.get("nombre", ""), key=f"{clave}_n")
    c1, c2 = st.columns(2)
    tiempo = c1.number_input("Tiempo (min)", min_value=1, value=int(v.get("tiempo_min", 20)), key=f"{clave}_t")
    niveles = ["fácil", "media", "difícil"]
    idx = niveles.index(v["dificultad"]) if v.get("dificultad") in niveles else 0
    dif = c2.selectbox("Dificultad", niveles, index=idx, key=f"{clave}_d")
    tags = st.text_input("Etiquetas (separadas por coma)", value=", ".join(v.get("etiquetas", [])), key=f"{clave}_e")
    ings = st.text_area("Ingredientes (uno por línea: nombre, cantidad)", value=ui.ingredientes_a_texto(v.get("ingredientes", [])), key=f"{clave}_i", height=130)
    pasos = st.text_area("Pasos (uno por línea)", value="\n".join(v.get("pasos", [])), key=f"{clave}_p", height=130)
    publica = st.toggle("Compartir con la comunidad", value=v.get("publica", bool(valores)), key=f"{clave}_pub")
    return {
        "publica": publica,
        "nombre": nombre.strip(),
        "tiempo_min": int(tiempo),
        "dificultad": dif,
        "etiquetas": [t.strip().lower() for t in tags.split(",") if t.strip()],
        "ingredientes": ui.parsear_ingredientes(ings),
        "pasos": [p.strip() for p in pasos.splitlines() if p.strip()],
    }


# ---- LEER (con filtros)
with tab_ver:
    vistas = {"Todas": "todas", "Mis recetas": "mias", "Comunidad": "comunidad"}
    vista = st.radio("Mostrar", list(vistas), horizontal=True)
    col_a, col_b = st.columns(2)
    texto = col_a.text_input("Buscar por nombre")
    etiqueta = col_b.selectbox(" Etiqueta", ["(todas)"] + etiquetas)
    recetas = mongo_db.listar_recetas(None if etiqueta == "(todas)" else etiqueta, texto or None, usuario["id"], vistas[vista])

    if not recetas:
        st.info("No hay recetas con ese filtro.")
    columnas = st.columns(3)
    for i, r in enumerate(recetas):
        with columnas[i % 3]:
            with ui.tarjeta(f"receta_{r['_id']}"):
                ui.titulo_receta(r["nombre"])
                autor = "Tú" if r.get("creada_por") == usuario["id"] else r.get("creada_por_nombre", "Comunidad")
                st.caption(f":material/person: Por: {autor}")
                st.markdown(
                    (ui.pill("IA", "pill-mg") if r.get("origen") == "ia" else "")
                    + ui.pill(f"⏱  {r.get('tiempo_min', '?')} min", "pill-both")
                    + ui.pill(r.get("dificultad", ""), "pill-both")
                    + ui.pill("Pública" if r.get("publica", True) else "Privada")
                    + ui.pills(r.get("etiquetas", [])),
                    unsafe_allow_html=True,
                )
                promedio, total = mongo_db.promedio_calificacion(r["_id"])
                if total:
                    st.markdown(f'<span class="estrellas">★ {promedio}</span> · {ui.texto_calificaciones(total)}', unsafe_allow_html=True)
                else:
                    st.caption("Sin calificaciones todavía")
                with st.expander("Ver receta"):
                    st.markdown("**Ingredientes**")
                    for ing in r.get("ingredientes", []):
                        st.write(f"- {ing['nombre']}: {ing['cantidad']}")
                    st.markdown("**Pasos**")
                    for n, paso in enumerate(r.get("pasos", []), 1):
                        st.write(f"{n}. {paso}")

# ---- CREAR
with tab_crear:
    with st.form("crear_receta", clear_on_submit=True):
        nueva = _formulario("nueva")
        if st.form_submit_button("Guardar receta", icon=":material/save:"):
            if not nueva["nombre"] or not nueva["ingredientes"]:
                st.warning("Pon un nombre y al menos un ingrediente.")
            elif ui.intentar(mongo_db.crear_receta, {**nueva, "creada_por": usuario["id"], "creada_por_nombre": usuario["nombre"]}, exito="Receta creada"):
                st.rerun()

with tab_editar:
    todas = mongo_db.listar_recetas(usuario_id=usuario["id"], vista="mias")
    if todas:
        sel = st.selectbox("Elige una receta", todas, format_func=lambda r: r["nombre"], key="r_edit")
        with st.form(f"editar_receta_{sel['_id']}"):
            editada = _formulario(f"ed_{sel['_id']}", sel)
            if st.form_submit_button("Guardar cambios", icon=":material/save:"):
                if ui.intentar(mongo_db.actualizar_receta, sel["_id"], editada, usuario["id"], exito="Receta actualizada"):
                    st.rerun()
        st.caption("Eliminar una receta también borra sus comentarios.")
        if st.button("Eliminar receta", icon=":material/delete:"):
            if ui.intentar(mongo_db.eliminar_receta, sel["_id"], usuario["id"], exito="Receta eliminada"):
                st.rerun()
    else:
        st.info("Aún no tienes recetas propias.")