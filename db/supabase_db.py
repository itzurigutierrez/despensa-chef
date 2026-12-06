"""Acceso a Supabase (PostgreSQL): usuarios, ingredientes y despensa.

Conexión: librería oficial `supabase` con SUPABASE_URL y SUPABASE_KEY
(Secret key, solo en el servidor). Las tablas tienen RLS activado.
"""
from datetime import date
from functools import lru_cache

from supabase import create_client

from config import exigir_secret
from db.seguridad import hash_password, verificar_password

CAMPOS_PUBLICOS = "id, nombre, correo, fecha_registro"  # nunca se lee password_hash salvo al iniciar sesión


@lru_cache(maxsize=1)
def _cliente():
    return create_client(exigir_secret("SUPABASE_URL"), exigir_secret("SUPABASE_KEY"))


def _fecha(valor):
    if isinstance(valor, date):
        return valor.isoformat()
    return valor


# ---------------------------------------------------------------- USUARIOS
def registrar_usuario(nombre: str, correo: str, password: str):
    """CREATE: crea la cuenta con la contraseña hasheada."""
    correo = correo.strip().lower()
    existe = _cliente().table("usuarios").select("id").eq("correo", correo).execute().data
    if existe:
        raise ValueError("Ese correo ya está registrado.")
    fila = {"nombre": nombre.strip(), "correo": correo, "password_hash": hash_password(password)}
    creado = _cliente().table("usuarios").insert(fila).execute().data[0]
    return {k: creado[k] for k in ("id", "nombre", "correo")}


def autenticar(correo: str, password: str):
    """READ: devuelve el usuario si correo y contraseña son correctos; si no, None."""
    filas = (
        _cliente()
        .table("usuarios")
        .select("id, nombre, correo, password_hash")
        .eq("correo", correo.strip().lower())
        .execute()
        .data
    )
    if filas and verificar_password(password, filas[0].get("password_hash")):
        u = filas[0]
        return {"id": u["id"], "nombre": u["nombre"], "correo": u["correo"]}
    return None


def obtener_usuario(usuario_id: int):
    filas = _cliente().table("usuarios").select(CAMPOS_PUBLICOS).eq("id", usuario_id).execute().data
    return filas[0] if filas else None


def actualizar_perfil(usuario_id: int, nombre: str, correo: str):
    """UPDATE: nombre y correo."""
    cambios = {"nombre": nombre.strip(), "correo": correo.strip().lower()}
    return _cliente().table("usuarios").update(cambios).eq("id", usuario_id).execute().data


def cambiar_password(usuario_id: int, actual: str, nueva: str):
    """UPDATE: cambia la contraseña verificando la actual."""
    filas = _cliente().table("usuarios").select("password_hash").eq("id", usuario_id).execute().data
    if not filas or not verificar_password(actual, filas[0].get("password_hash")):
        raise ValueError("La contraseña actual no es correcta.")
    nuevo_hash = hash_password(nueva)
    return _cliente().table("usuarios").update({"password_hash": nuevo_hash}).eq("id", usuario_id).execute().data


def eliminar_usuario(usuario_id: int):
    """DELETE: borra la cuenta (y su despensa por ON DELETE CASCADE)."""
    return _cliente().table("usuarios").delete().eq("id", usuario_id).execute().data


# ------------------------------------------------------------- INGREDIENTES
def listar_ingredientes():
    return _cliente().table("ingredientes").select("*").order("nombre").execute().data


def crear_ingrediente(nombre: str, categoria: str, unidad: str):
    fila = {"nombre": nombre.strip().lower(), "categoria": categoria.strip() or None, "unidad": unidad.strip()}
    return _cliente().table("ingredientes").insert(fila).execute().data


def actualizar_ingrediente(ingrediente_id: int, nombre: str, categoria: str, unidad: str):
    cambios = {"nombre": nombre.strip().lower(), "categoria": categoria.strip() or None, "unidad": unidad.strip()}
    return _cliente().table("ingredientes").update(cambios).eq("id", ingrediente_id).execute().data


def eliminar_ingrediente(ingrediente_id: int):
    return _cliente().table("ingredientes").delete().eq("id", ingrediente_id).execute().data


# ----------------------------------------------------------------- DESPENSA
def listar_despensa(usuario_id: int):
    """Despensa del usuario con el nombre y la unidad de cada ingrediente."""
    filas = (
        _cliente()
        .table("despensa")
        .select("id, cantidad, fecha_caducidad, ingrediente_id, ingredientes(nombre, unidad)")
        .eq("usuario_id", usuario_id)
        .order("fecha_caducidad")
        .execute()
        .data
    )
    for f in filas:
        ing = f.pop("ingredientes", None) or {}
        f["nombre"] = ing.get("nombre")
        f["unidad"] = ing.get("unidad")
    return filas


def agregar_a_despensa(usuario_id: int, ingrediente_id: int, cantidad: float, caducidad):
    fila = {
        "usuario_id": usuario_id,
        "ingrediente_id": ingrediente_id,
        "cantidad": cantidad,
        "fecha_caducidad": _fecha(caducidad),
    }
    return _cliente().table("despensa").insert(fila).execute().data


def actualizar_despensa(despensa_id: int, cantidad: float, caducidad):
    cambios = {"cantidad": cantidad, "fecha_caducidad": _fecha(caducidad)}
    return _cliente().table("despensa").update(cambios).eq("id", despensa_id).execute().data


def eliminar_de_despensa(despensa_id: int):
    return _cliente().table("despensa").delete().eq("id", despensa_id).execute().data
