import streamlit as st

import ui
from db import ia, integracion, mongo_db, supabase_db

usuario = ui.usuario_actual()
ui.encabezado(
    "¿Qué puedo cocinar?",
    "Cruzo tu despensa (Supabase) con las recetas (MongoDB) para decirte qué te conviene hacer.",
    "ambas",
)


try:
    despensa = supabase_db.listar_despensa(usuario["id"])
except Exception as e:  # noqa: BLE001
    st.error(f"No se pudo leer tu despensa en Supabase: {e}")
    st.stop()
nombres = sorted({f["nombre"] for f in despensa if f.get("nombre") and (f.get("cantidad") or 0) > 0})

if "ia_mensaje" in st.session_state:
    st.success(st.session_state.pop("ia_mensaje"))

with ui.tarjeta("ia"):
    st.caption(
        "La IA inventa recetas con tu despensa y las guarda como privadas; "
        "puedes compartirlas desde Recetas. Solo se envían los nombres de tus ingredientes."
    )
    if nombres:
        st.markdown("Con: " + ui.pills(nombres, "pill-have"), unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    cuantas = c1.slider("¿Cuántas recetas?", 1, 5, 3)
    tipo = c2.selectbox("Tipo de comida", ["cualquiera", "desayuno", "comida", "cena", "postre", "snack"])
    with st.container(key="cta_ia"):
        generar = st.button("Generar recetas", disabled=not nombres)
    if not nombres:
        st.info("Agrega ingredientes a tu despensa para poder generar recetas.")

if generar:
    try:
        with st.spinner("La IA está cocinando ideas..."):
            nuevas = ia.generar_recetas(nombres, cuantas, tipo)
            for receta in nuevas:
                receta["creada_por"] = usuario["id"]
                receta["creada_por_nombre"] = usuario["nombre"]
                receta["publica"] = False
                mongo_db.crear_receta(receta)
        st.session_state["ia_mensaje"] = f"Listo: se guardaron {len(nuevas)} receta(s) nuevas en tu recetario"
        st.rerun()
    except ia.ErrorIA as e:
        st.error(str(e))
    except RuntimeError as e:  
        st.warning(f"{e} La clave gratuita se obtiene en aistudio.google.com.")
    except Exception as e:  # noqa: BLE001
        st.error(f"No se pudieron generar o guardar las recetas: {e}")

st.markdown("### Lo que puedes cocinar")
minimo = st.slider("Coincidencia mínima (%)", 0, 100, 0, step=10)

try:
    resultados = integracion.que_puedo_cocinar(usuario["id"])
except Exception as e:  # noqa: BLE001
    st.error(f"No se pudo calcular: {e}")
    st.stop()

resultados = [r for r in resultados if r["porcentaje"] >= minimo]
if not resultados:
    st.info("No hay recetas con esa coincidencia. Agrega ingredientes o genera recetas con IA.")

for r in resultados:
    receta = r["receta"]
    with ui.tarjeta(f"cocinar_{receta['_id']}"):
        izq, der = st.columns([4, 1])
        with izq:
            ui.titulo_receta(receta["nombre"])
            marca = ui.pill("IA", "pill-mg") if receta.get("origen") == "ia" else ""
            st.markdown(
                marca
                + ui.pill(f"⏱{receta.get('tiempo_min', '?')} min", "pill-both")
                + ui.pills(receta.get("etiquetas", [])),
                unsafe_allow_html=True,
            )
        with der:
            st.markdown(f'<div class="pct-grande" style="text-align:right">{r["porcentaje"]}%</div>', unsafe_allow_html=True)
        st.progress(r["porcentaje"] / 100)
        c1, c2 = st.columns(2)
        c1.markdown("**Ya tienes**")
        c1.markdown(ui.pills(r["tengo"], "pill-have") or "—", unsafe_allow_html=True)
        c2.markdown("**Te falta**")
        if r["faltan"]:
            c2.markdown(ui.pills(r["faltan"], "pill-miss"), unsafe_allow_html=True)
        else:
            c2.success("¡Nada! Ya puedes cocinarla.")
        with st.expander("Ver pasos"):
            for n, paso in enumerate(receta.get("pasos", []), 1):
                st.write(f"{n}. {paso}")
