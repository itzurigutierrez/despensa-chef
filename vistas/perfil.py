import streamlit as st

import ui
ui.estilos()
from db import supabase_db

usuario = ui.usuario_actual()
ui.encabezado("Mi perfil", "Tus datos de cuenta.", "supabase")

try:
    datos = supabase_db.obtener_usuario(usuario["id"])  # READ
except Exception as e:  # noqa: BLE001
    st.error(f"No se pudo leer Supabase: {e}")
    st.stop()

if not datos:
    st.error("Tu cuenta ya no existe.")
    ui.cerrar_sesion()
    st.stop()

tab_datos, tab_pass, tab_borrar = st.tabs(["Mis datos", "Contraseña", "Eliminar cuenta"])

# ---- ACTUALIZAR datos
with tab_datos:
    with st.form("editar_perfil"):
        nombre = st.text_input("Nombre", value=datos["nombre"])
        correo = st.text_input("Correo", value=datos["correo"])
        st.caption(f"Cuenta creada el {str(datos.get('fecha_registro', ''))[:10]}")
        if st.form_submit_button("Guardar cambios"):
            if not nombre.strip() or "@" not in correo:
                st.warning("Escribe un nombre y un correo válido.")
            elif ui.intentar(supabase_db.actualizar_perfil, usuario["id"], nombre, correo, exito="Perfil actualizado ✅"):
                ui.iniciar_sesion({"id": usuario["id"], "nombre": nombre.strip(), "correo": correo.strip().lower()})
                st.rerun()

with tab_pass:
    with st.form("cambiar_password", clear_on_submit=True):
        actual = st.text_input("Contraseña actual", type="password")
        nueva = st.text_input("Contraseña nueva (mínimo 6 caracteres)", type="password")
        if st.form_submit_button("Cambiar contraseña"):
            if len(nueva) < 6:
                st.warning("La contraseña nueva debe tener al menos 6 caracteres.")
            else:
                ui.intentar(supabase_db.cambiar_password, usuario["id"], actual, nueva, exito="Contraseña actualizada")

# ---- ELIMINAR cuenta
with tab_borrar:
    st.warning("Esto borra tu cuenta y tu despensa. No se puede deshacer.")
    confirmar = st.checkbox("Entiendo y quiero eliminar mi cuenta")
    if st.button("Eliminar mi cuenta", disabled=not confirmar):
        if ui.intentar(supabase_db.eliminar_usuario, usuario["id"], exito="Cuenta eliminada"):
            ui.cerrar_sesion()
            st.rerun()
