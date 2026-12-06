"""Integración de ambas bases de datos.

"¿Qué puedo cocinar?" cruza:
  - la DESPENSA del usuario  -> Supabase (SQL)
  - las RECETAS              -> MongoDB Atlas (NoSQL)

El cruce se hace por el nombre del ingrediente (sin acentos ni mayúsculas).
`calcular_coincidencias` es una función pura (fácil de probar).
"""
import unicodedata


BASICOS = {"sal", "agua", "aceite", "pimienta", "sal y pimienta", "aceite vegetal", "aceite de oliva"}


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.strip().lower()


def calcular_coincidencias(despensa: list[dict], recetas: list[dict]) -> list[dict]:
    """Devuelve las recetas ordenadas por porcentaje de coincidencia."""
    en_despensa = {
        normalizar(f["nombre"]) for f in despensa if f.get("nombre") and (f.get("cantidad") or 0) > 0
    }
    resultado = []
    for receta in recetas:
        # Los básicos (sal, agua...) se asumen disponibles y no cuentan en el porcentaje.
        ingredientes = [i for i in receta.get("ingredientes", []) if normalizar(i["nombre"]) not in BASICOS]
        if not ingredientes:
            continue
        tengo, faltan = [], []
        for ing in ingredientes:
            (tengo if normalizar(ing["nombre"]) in en_despensa else faltan).append(ing["nombre"])
        resultado.append(
            {
                "receta": receta,
                "porcentaje": round(100 * len(tengo) / len(ingredientes)),
                "tengo": tengo,
                "faltan": faltan,
            }
        )
    resultado.sort(key=lambda r: (-r["porcentaje"], r["receta"].get("nombre", "")))
    return resultado


def que_puedo_cocinar(usuario_id: int) -> list[dict]:
    # Importes aquí para poder probar calcular_coincidencias sin credenciales.
    from db import mongo_db, supabase_db

    despensa = supabase_db.listar_despensa(usuario_id)  # Supabase
    recetas = mongo_db.listar_recetas(usuario_id=usuario_id)  # MongoDB
    return calcular_coincidencias(despensa, recetas)
