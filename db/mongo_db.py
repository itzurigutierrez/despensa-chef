"""Acceso a MongoDB Atlas: colecciones `recetas` y `comentarios`.

Conexión: `pymongo` con MONGO_URI (cadena mongodb+srv://...) y, opcionalmente,
MONGO_DB (por defecto `despensa_chef`).

Recetas mixtas: `publica` = False solo la ve quien la creó (`creada_por`).
Las recetas antiguas sin el campo `publica` se consideran públicas.
"""
from datetime import datetime
from functools import lru_cache

from bson import ObjectId
from pymongo import MongoClient

from config import exigir_secret, get_secret


@lru_cache(maxsize=1)
def _db():
    cliente = MongoClient(exigir_secret("MONGO_URI"), serverSelectionTimeoutMS=8000)
    return cliente[get_secret("MONGO_DB") or "despensa_chef"]


def _con_id_texto(doc):
    if doc and "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc


# ------------------------------------------------------------------ RECETAS
def _visibles(usuario_id=None, vista: str = "todas"):
    publicas = {"publica": {"$ne": False}}
    if usuario_id is None:
        return publicas
    if vista == "mias":
        return {"creada_por": usuario_id}
    if vista == "comunidad":
        return publicas
    return {"$or": [publicas, {"creada_por": usuario_id}]}


def listar_recetas(etiqueta: str | None = None, texto: str | None = None, usuario_id=None, vista: str = "todas"):
    filtro = _visibles(usuario_id, vista)
    if etiqueta:
        filtro["etiquetas"] = etiqueta
    if texto:
        filtro["nombre"] = {"$regex": texto, "$options": "i"}
    return [_con_id_texto(d) for d in _db().recetas.find(filtro).sort("nombre", 1)]


def obtener_receta(receta_id: str):
    return _con_id_texto(_db().recetas.find_one({"_id": ObjectId(receta_id)}))


def etiquetas_disponibles(usuario_id=None):
    return sorted(e for e in _db().recetas.distinct("etiquetas", _visibles(usuario_id)) if e)


def crear_receta(receta: dict):
    receta.setdefault("publica", False)
    return str(_db().recetas.insert_one(receta).inserted_id)


def actualizar_receta(receta_id: str, cambios: dict, usuario_id):
    """Solo modifica la receta si pertenece al usuario."""
    filtro = {"_id": ObjectId(receta_id), "creada_por": usuario_id}
    return _db().recetas.update_one(filtro, {"$set": cambios}).modified_count


def eliminar_receta(receta_id: str, usuario_id):
    """Borra la receta (solo si es del usuario) y también sus comentarios."""
    filtro = {"_id": ObjectId(receta_id), "creada_por": usuario_id}
    borradas = _db().recetas.delete_one(filtro).deleted_count
    if borradas:
        _db().comentarios.delete_many({"receta_id": receta_id})
    return borradas


# -------------------------------------------------------------- COMENTARIOS
def listar_comentarios(receta_id: str):
    cursor = _db().comentarios.find({"receta_id": receta_id}).sort("fecha", -1)
    return [_con_id_texto(d) for d in cursor]


def crear_comentario(receta_id: str, usuario_id: int, usuario_nombre: str, texto: str, calificacion: int):
    doc = {
        "receta_id": receta_id,
        "usuario_id": usuario_id,
        "usuario_nombre": usuario_nombre,
        "texto": texto.strip(),
        "calificacion": int(calificacion),
        "fecha": datetime.now(),
    }
    return str(_db().comentarios.insert_one(doc).inserted_id)


def actualizar_comentario(comentario_id: str, texto: str, calificacion: int):
    cambios = {"texto": texto.strip(), "calificacion": int(calificacion)}
    return _db().comentarios.update_one({"_id": ObjectId(comentario_id)}, {"$set": cambios}).modified_count


def eliminar_comentario(comentario_id: str):
    return _db().comentarios.delete_one({"_id": ObjectId(comentario_id)}).deleted_count


def promedio_calificacion(receta_id: str):
    """Promedio y número de calificaciones (aggregation pipeline)."""
    res = list(
        _db().comentarios.aggregate(
            [
                {"$match": {"receta_id": receta_id}},
                {"$group": {"_id": None, "promedio": {"$avg": "$calificacion"}, "total": {"$sum": 1}}},
            ]
        )
    )
    if not res:
        return None, 0
    return round(res[0]["promedio"], 1), res[0]["total"]