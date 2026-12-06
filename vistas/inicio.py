import base64
from datetime import date, timedelta
from pathlib import Path

import streamlit as st

import ui
from db import integracion, mongo_db, supabase_db

usuario = ui.usuario_actual()
primer_nombre = usuario["nombre"].split()[0]

LOGO = Path(__file__).parent.parent / "assets" / "logo.svg"
imagen = ""
if LOGO.exists():
    datos = base64.b64encode(LOGO.read_bytes()).decode()
    imagen = f'<img src="data:image/svg+xml;base64,{datos}" alt="Logo">'

st.markdown(
    """<style>
    .banner { background:#5C7A61; border-radius:24px; padding:1.8rem 2rem; margin-bottom:.8rem;
        display:flex; justify-content:space-between; align-items:center; gap:1rem; }
    .banner h1 { color:#FAF7F2 !important; margin:0; }
    .banner p { color:#EFE8DC; margin:.3rem 0 0 0; }
    .banner img { width:120px; border-radius:36px; }
    [data-testid="stPageLink"] a { background:#F3DACD; border-radius:14px; padding:.7rem 1rem; justify-content:center; }
    @media (max-width:640px) { .banner img { width:72px; } }
    </style>""",
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="banner"><div><h1>Hola, {ui.html.escape(primer_nombre)}</h1>'
    f"<p>Esto es lo que hay hoy en tu cocina.</p></div>{imagen}</div>",
    unsafe_allow_html=True,
)

a1, a2, a3 = st.columns(3)
a1.page_link("vistas/despensa.py", label="Agregar a mi despensa", icon=":material/add_circle:", width="stretch")
a2.page_link("vistas/que_puedo_cocinar.py", label="¿Qué puedo cocinar?", icon=":material/skillet:", width="stretch")
a3.page_link("vistas/recetas.py", label="Ver recetas", icon=":material/menu_book:", width="stretch")
st.write("")

despensa, recetas = [], []
try:
    despensa = supabase_db.listar_despensa(usuario["id"])
except Exception as e:  # noqa: BLE001
    st.error(f"Supabase: {e}")
try:
    recetas = mongo_db.listar_recetas(usuario_id=usuario["id"])
except Exception as e:  # noqa: BLE001
    st.error(f"MongoDB: {e}")

limite = date.today() + timedelta(days=7)
pronto = [f for f in despensa if f.get("fecha_caducidad") and date.fromisoformat(f["fecha_caducidad"]) <= limite]

c1, c2, c3 = st.columns(3)
c1.metric(":material/kitchen: En tu despensa", len(despensa))
c2.metric(":material/menu_book: Recetas disponibles", len(recetas))
c3.metric(":material/schedule: Caducan en 7 días", len(pronto))

st.write("")
izq, der = st.columns(2)

with izq:
    with ui.tarjeta("inicio_mejor"):
        st.markdown("### :material/skillet: Tu mejor opción hoy")
        try:
            sugerencias = integracion.que_puedo_cocinar(usuario["id"]) if despensa and recetas else []
        except Exception as e:  # noqa: BLE001
            sugerencias = []
            st.error(f"No se pudo calcular: {e}")
        if sugerencias:
            mejor = sugerencias[0]
            ui.titulo_receta(mejor["receta"]["nombre"])
            st.markdown(f'<span class="pct-grande">{mejor["porcentaje"]}%</span> de coincidencia', unsafe_allow_html=True)
            if mejor["faltan"]:
                st.markdown("Te falta:<br>" + ui.pills(mejor["faltan"], "pill-miss"), unsafe_allow_html=True)
            else:
                st.success("¡Ya tienes todo para cocinarla!", icon=":material/check_circle:")
        else:
            st.info("Agrega ingredientes a tu despensa para recibir sugerencias.", icon=":material/add_circle:")

with der:
    with ui.tarjeta("inicio_caducan"):
        st.markdown("### :material/schedule: Cocínalos pronto")
        if pronto:
            for f in pronto:
                dias = (date.fromisoformat(f["fecha_caducidad"]) - date.today()).days
                cuando = "vencido" if dias < 0 else ("hoy" if dias == 0 else f"en {dias} día(s)")
                st.markdown(f"**{f['nombre']}** · caduca {cuando}")
        else:
            st.write("Nada caduca esta semana.")

if recetas:
    st.write("")
    st.markdown("### :material/favorite: Para inspirarte")
    for i, (columna, receta) in enumerate(zip(st.columns(3), recetas[:3])):
        with columna:
            with ui.tarjeta(f"inspira_{i}"):
                ui.titulo_receta(receta["nombre"])
                st.page_link("vistas/recetas.py", label="Ver en recetas", icon=":material/arrow_forward:")