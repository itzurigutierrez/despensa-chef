"""Se ejecuta una sola vez: pone a tu nombre las recetas que no tienen dueño."""
from db import mongo_db

recetas = mongo_db._db().recetas
duenos = recetas.distinct("creada_por")
if len(duenos) != 1:
    print("No cambié nada. Dueños encontrados:", duenos)
else:
    r = recetas.update_many({"creada_por": {"$exists": False}}, {"$set": {"creada_por": duenos[0], "publica": True}})
    print("Recetas asignadas:", r.modified_count)