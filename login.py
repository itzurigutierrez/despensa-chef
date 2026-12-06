"""Pantalla de inicio de sesión y registro."""
import base64
from pathlib import Path

import streamlit as st

import ui
from db import supabase_db

LOGO = Path(__file__).parent / "assets" / "logo.svg"

CSS = """
<style>
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] { display: none !important; }
.block-container { max-width: 1050px; padding-top: 4rem; }
.marca { background: linear-gradient(145deg, #5C7A61, #233025); border-radius: 28px;
    padding: 3rem 2.4rem; min-height: 520px; display: flex; flex-direction: column;
    justify-content: center; }
.marca img { width: 88px; margin-bottom: 1.4rem; border: 2px solid #A3B899; border-radius: 22px; }
.marca h1 { color: #FAF7F2 !important; font-size: 2.6rem; margin: 0; }
.marca p { color: #EFE8DC; font-size: 1.05rem; }
.marca ul { list-style: none; padding: 0; margin-top: 1.2rem; }
.marca li { color: #FAF7F2; margin: .7rem 0; padding-left: .9rem; border-left: 3px solid #D48C70; }
@media (max-width: 640px) {
    .block-container { padding-top: 1.5rem; }
    .marca { min-height: auto; padding: 1.8rem 1.4rem; }
    .marca ul { display: none; }
}
</style>
"""


def mostrar():
    st.markdown(CSS, unsafe_allow_html=True)
    logo = base64.b64encode(LOGO.read_bytes()).decode()
    izquierda, derecha = st.columns([1, 1], gap="large", vertical_alignment="center")

    with izquierda:
        st.markdown(
            f'<div class="marca"><img src="data:image/svg+xml;base64,{logo}" alt="Logo">'
            "<h1>Despensa Chef</h1>"
            "<p>Cocina con lo que ya tienes en casa y deja de tirar comida.</p>"
            "<ul><li>Controla tu despensa</li><li>Descubre qué puedes cocinar</li>"
            "<li>Aprovecha antes de que caduque</li></ul></div>",
            unsafe_allow_html=True,
        )

    with derecha:
        st.markdown("## Te damos la bienvenida")
        tab_in, tab_reg = st.tabs([":material/login: Ingresar", ":material/person_add: Crear cuenta"])

        with tab_in:
            with st.form("form_login"):
                correo = st.text_input("Correo", placeholder="tucorreo@ejemplo.com")
                password = st.text_input("Contraseña", type="password")
                enviar = st.form_submit_button("Ingresar", use_container_width=True)
            if enviar:
                if not correo.strip() or not password:
                    st.warning("Escribe tu correo y tu contraseña.")
                else:
                    try:
                        usuario = supabase_db.autenticar(correo, password)
                    except Exception as e:  # noqa: BLE001
                        st.error(f"No se pudo conectar a Supabase: {e}")
                    else:
                        if usuario:
                            ui.iniciar_sesion(usuario)
                            st.rerun()
                        st.error("Correo o contraseña incorrectos.")

        with tab_reg:
            with st.form("form_registro"):
                nombre = st.text_input("Nombre")
                correo_r = st.text_input("Correo", key="correo_registro")
                pw1 = st.text_input("Contraseña (mínimo 6 caracteres)", type="password", key="pw_registro")
                pw2 = st.text_input("Repite la contraseña", type="password")
                crear = st.form_submit_button("Crear mi cuenta", use_container_width=True)
            if crear:
                if not nombre.strip() or "@" not in correo_r:
                    st.warning("Escribe tu nombre y un correo válido.")
                elif len(pw1) < 6:
                    st.warning("La contraseña debe tener al menos 6 caracteres.")
                elif pw1 != pw2:
                    st.warning("Las contraseñas no coinciden.")
                else:
                    try:
                        usuario = supabase_db.registrar_usuario(nombre, correo_r, pw1)
                    except ValueError as e:
                        st.error(str(e))
                    except Exception as e:  # noqa: BLE001
                        st.error(f"No se pudo crear la cuenta: {e}")
                    else:
                        ui.iniciar_sesion(usuario)
                        st.rerun()