"""Estilo, sesión y utilidades de interfaz compartidas por todas las pantallas.

Paleta:
  Creamy Vanilla #FAF7F2 (fondo)      Sand Beige #EFE8DC (tarjetas)
  Sage Green     #5C7A61 (primario)   Matcha Green #A3B899 (acento)
  Forest Green   #233025 (texto)      Terracotta   #D48C70 (call-to-action)
"""
import html

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=DM+Sans:wght@400;500;600&display=swap');

.stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea, .stApp button {
    font-family: 'DM Sans', sans-serif;
}
h1, h2, h3, .hero-titulo {
    font-family: 'Fraunces', serif !important;
    color: #233025;
    letter-spacing: -0.01em;
}
footer, [data-testid="stDeployButton"], [data-testid="stAppDeployButton"], .stAppDeployButton { display: none !important; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.2rem; max-width: 1100px; }

[data-testid="stSidebar"] { background: #EFE8DC; border-right: 1px solid #E0D7C5; }
.usuario-card { background:#FAF7F2; border-radius:16px; padding:.9rem 1rem; margin:.4rem 0 .6rem 0;
    border:1px solid #E0D7C5; }
.usuario-card b { color:#233025; font-size:1rem; }
.usuario-card span { color:#5C7A61; font-size:.82rem; word-break:break-all; }

[class*="st-key-card"], [data-testid="stForm"] {
    background:#EFE8DC !important; border:1px solid #E3DAC8 !important; border-radius:18px !important;
    padding:.7rem .9rem;
}
[data-testid="stForm"] { padding:1.1rem 1.2rem; }
[data-testid="stMetric"] { background:#EFE8DC; border:1px solid #E3DAC8; padding:1rem 1.2rem; border-radius:18px; }
[data-testid="stMetricValue"] { font-family:'Fraunces', serif; color:#5C7A61; }
[data-testid="stExpander"] { background:#FAF7F2; border:1px solid #DDD3BF; border-radius:14px; }

.stButton button, .stDownloadButton button {
    background:#5C7A61; color:#FAF7F2; border:none; border-radius:12px; font-weight:500; padding:.5rem 1.1rem;
}
.stButton button:hover, .stDownloadButton button:hover { background:#4A664F; color:#FAF7F2; border:none; }
.stFormSubmitButton button, [class*="st-key-cta"] button {
    background:#D48C70; color:#233025; border:none; border-radius:12px; font-weight:600; padding:.55rem 1.2rem;
}
.stFormSubmitButton button:hover, [class*="st-key-cta"] button:hover { background:#C97D5E; color:#233025; border:none; }
.stButton button p, .stFormSubmitButton button p { color:inherit; }

.stTextInput input, .stNumberInput input, .stTextArea textarea, .stDateInput input,
div[data-baseweb="select"] > div { background:#FAF7F2 !important; border-radius:12px !important; border:1px solid #D9D0BE !important; }

.stTabs [data-baseweb="tab-list"] { gap:.4rem; border-bottom:1px solid #DDD3BF; }
.stTabs [data-baseweb="tab"] { border-radius:12px 12px 0 0; padding:.5rem 1rem; }

.pill { display:inline-block; padding:.15rem .75rem; border-radius:999px; font-size:.78rem; font-weight:600;
    margin:0 .35rem .35rem 0; }
.pill-sb { background:#5C7A61; color:#FAF7F2; }
.pill-mg { background:#D48C70; color:#233025; }
.pill-both { background:#A3B899; color:#233025; }
.pill-tag { background:#FAF7F2; color:#233025; border:1px solid #D9D0BE; }
.pill-have { background:#A3B899; color:#233025; }
.pill-miss { background:#F3DACD; color:#233025; }

.encabezado { margin-bottom:1.1rem; }
.encabezado h1 { margin:0 0 .25rem 0; }
.encabezado p { margin:0 0 .5rem 0; color:#4C5E50; }
.hero { background:#5C7A61; border-radius:22px; padding:1.7rem 1.9rem; margin-bottom:1.2rem; color:#FAF7F2; }
.hero .hero-titulo { color:#FAF7F2; font-size:2.1rem; font-weight:700; margin:0; }
.hero p { color:#EFE8DC; margin:.35rem 0 0 0; font-size:1.02rem; }
.receta-titulo { font-family:'Fraunces', serif; font-size:1.2rem; font-weight:700; color:#233025; margin:.2rem 0 .35rem 0; }
.estrellas { color:#D48C70; font-weight:600; }
.pct-grande { font-family:'Fraunces', serif; font-size:2rem; font-weight:700; color:#5C7A61; line-height:1; }
</style>
"""


ORIGENES = {
    "supabase": ("pill-sb", "Supabase · SQL"),
    "mongo": ("pill-mg", "MongoDB Atlas · NoSQL"),
    "ambas": ("pill-both", "Supabase + MongoDB"),
}


def estilos():
    st.markdown(CSS, unsafe_allow_html=True)


def usuario_actual():
    return st.session_state.get("usuario")


def iniciar_sesion(usuario: dict):
    st.session_state["usuario"] = usuario


def cerrar_sesion():
    st.session_state.pop("usuario", None)


def pill(texto: str, clase: str = "pill-tag") -> str:
    return f'<span class="pill {clase}">{html.escape(str(texto))}</span>'


def pills(textos, clase: str = "pill-tag") -> str:
    return "".join(pill(t, clase) for t in textos)


def encabezado(titulo: str, subtitulo: str = "", origen: str | None = None):
    badge = ""
    if origen in ORIGENES:
        clase, texto = ORIGENES[origen]
        badge = f'<span class="pill {clase}">{texto}</span>'
    sub = f"<p>{html.escape(subtitulo)}</p>" if subtitulo else ""
    st.markdown(f'<div class="encabezado"><h1>{html.escape(titulo)}</h1>{sub}{badge}</div>', unsafe_allow_html=True)


def texto_calificaciones(total: int) -> str:
    return f"{total} calificación" if total == 1 else f"{total} calificaciones"


def titulo_receta(nombre: str):
    st.markdown(f'<div class="receta-titulo">{html.escape(str(nombre))}</div>', unsafe_allow_html=True)


def tarjeta(clave: str):
    """Contenedor con borde estilizado como tarjeta (la clave debe ser única)."""
    return st.container(border=True, key=f"card_{clave}")


def intentar(funcion, *args, exito: str = "Listo"):
    """Ejecuta una operación de base de datos y muestra el resultado."""
    try:
        funcion(*args)
        st.success(exito, icon=":material/check_circle:")
        return True
    except Exception as e:  
        st.error(f"Ocurrió un error: {e}")
        return False


def barra_lateral(usuario: dict):
    with st.sidebar:
        st.markdown(
            f'<div class="usuario-card"><b>{html.escape(usuario["nombre"])}</b><br>'
            f'<span>{html.escape(usuario["correo"])}</span></div>',
            unsafe_allow_html=True,
        )
        if st.button("Cerrar sesión", icon=":material/logout:", width="stretch"):
            cerrar_sesion()
            st.rerun()


def parsear_ingredientes(texto: str):
    """Convierte líneas 'nombre, cantidad' en [{'nombre':..., 'cantidad':...}]."""
    ingredientes = []
    for linea in texto.splitlines():
        if not linea.strip():
            continue
        partes = [p.strip() for p in linea.split(",", 1)]
        nombre = partes[0]
        cantidad = partes[1] if len(partes) > 1 else ""
        try:
            cantidad = float(cantidad) if "." in cantidad else int(cantidad)
        except ValueError:
            pass  
        ingredientes.append({"nombre": nombre, "cantidad": cantidad})
    return ingredientes


def ingredientes_a_texto(ingredientes):
    return "\n".join(f"{i['nombre']}, {i['cantidad']}" for i in ingredientes)