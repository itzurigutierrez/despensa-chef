"""Se ejecuta una sola vez: agrega el nombre del autor a las recetas que no lo tienen."""
from db import mongo_db

recetas = mongo_db._db().recetas
for dueno in recetas.distinct("creada_por"):
    filtro = {"creada_por": dueno, "creada_por_nombre": {"$exists": False}}
    pendientes = list(recetas.find(filtro))
    if not pendientes:
        continue
    print("\nRecetas del mismo autor:")
    for r in pendientes:
        print(" -", r["nombre"])
    nombre = input("Nombre del autor (Enter para omitir): ").strip()
    if nombre:
        recetas.update_many(filtro, {"$set": {"creada_por_nombre": nombre}})
        print("Listo")