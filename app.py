import streamlit as st

import login
import ui

st.set_page_config(page_title="Despensa Chef", page_icon=":material/skillet:", layout="wide")
ui.estilos()

usuario = ui.usuario_actual()
if not usuario:
    # Menú oculto: evita que quede la barra lateral al cerrar sesión
    st.navigation([st.Page(login.mostrar, title="Ingresar")], position="hidden").run()
    st.stop()

st.logo("assets/logo.svg", size="large")

navegacion = st.navigation(
    {
        "Cocina": [
            st.Page("vistas/inicio.py", title="Inicio", icon=":material/home:", default=True),
            st.Page("vistas/que_puedo_cocinar.py", title="¿Qué puedo cocinar?", icon=":material/skillet:"),
            st.Page("vistas/recetas.py", title="Recetas", icon=":material/menu_book:"),
            st.Page("vistas/comentarios.py", title="Comentarios", icon=":material/chat:"),
        ],
        "Mi cocina": [
            st.Page("vistas/despensa.py", title="Mi despensa", icon=":material/kitchen:"),
            st.Page("vistas/ingredientes.py", title="Ingredientes", icon=":material/grocery:"),
            st.Page("vistas/perfil.py", title="Mi perfil", icon=":material/person:"),
        ],
        "Proyecto": [
            st.Page("vistas/arquitectura.py", title="Arquitectura", icon=":material/account_tree:"),
        ],
    }
)
ui.barra_lateral(usuario)
navegacion.run()