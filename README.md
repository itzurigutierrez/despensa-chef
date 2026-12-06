# 🍳 Despensa Chef

Aplicación web (Python + Streamlit) con inicio de sesión que ayuda a decidir qué cocinar con los ingredientes que ya se tienen en casa, para no desperdiciar comida.

**Proyecto:** Unidad 3 · Integración de aplicaciones y bases de datos.

## Qué guarda cada base de datos

| Base | Tipo | Datos | Por qué |
|---|---|---|---|
| Supabase | SQL (PostgreSQL) | `usuarios`, `ingredientes`, `despensa` | Datos estructurados con relaciones e integridad |
| MongoDB Atlas | NoSQL | `recetas`, `comentarios` | Documentos de forma variable que crecen |

Integración: la pantalla **¿Qué puedo cocinar?** cruza la despensa (Supabase) con las recetas (MongoDB). La pantalla **Comentarios** usa el usuario de Supabase y guarda el comentario en MongoDB.

## Inicio de sesión

Cada persona crea su cuenta (nombre, correo y contraseña) y cada quien ve **su propia despensa**. Las contraseñas se guardan con PBKDF2-HMAC-SHA256 (sal aleatoria, 200,000 iteraciones), nunca en texto plano. Código en `db/seguridad.py`.

## Recetas automáticas con IA (gratis)

En **¿Qué puedo cocinar?**, el botón **✨ Generar recetas** toma tu despensa (Supabase), le pide a una IA que invente recetas y las guarda en MongoDB. Usa una API compatible con OpenAI (`db/ia.py`); por defecto Google Gemini con una clave gratuita de [Google AI Studio](https://aistudio.google.com). Solo se envían nombres de ingredientes. Variables: `AI_API_KEY` (obligatoria), `AI_BASE_URL` y `AI_MODEL` (opcionales; puedes usar Groq u otro proveedor compatible).

## Cómo conecta con cada base

- **Supabase:** `supabase-py` con `SUPABASE_URL` y `SUPABASE_KEY` (Secret key, solo en servidor). Tablas con RLS activado. Código en `db/supabase_db.py`.
- **MongoDB Atlas:** `pymongo` con `MONGO_URI`. Código en `db/mongo_db.py`.
- **Credenciales:** variables de entorno (`.env` local o *Secrets* en Streamlit Cloud), leídas en `config.py`. Nunca se suben a GitHub.

## Ejecutar en tu computadora

1. `pip install -r requirements.txt`
2. Copia `.env.example` como `.env` y llena tus valores.
3. Ejecuta `schema.sql` en el SQL Editor de Supabase (si ya tenías la tabla `usuarios`, basta con la línea `alter table usuarios add column if not exists password_hash text;`).
4. En MongoDB Atlas crea la base `despensa_chef` con las colecciones `recetas` y `comentarios`.
5. `streamlit run app.py` y crea tu cuenta en la pantalla de inicio.

## Desplegar en Streamlit Community Cloud

1. Sube el proyecto a GitHub (verifica que `.env` NO aparezca).
2. En share.streamlit.io crea la app apuntando a `app.py`.
3. En **Advanced settings → Secrets** pega:

```toml
SUPABASE_URL = "https://TU-PROYECTO.supabase.co"
SUPABASE_KEY = "sb_secret_..."
MONGO_URI = "mongodb+srv://..."
MONGO_DB = "despensa_chef"
AI_API_KEY = "tu_api_key_de_google_ai_studio"
```

4. En Atlas → Network Access permite `0.0.0.0/0` para que la nube pueda conectarse.

## Estructura

```
app.py                 Entrada: tema, login y navegación
login.py               Pantalla de ingreso y registro
ui.py                  Estilos (paleta), sesión y componentes
vistas/                Inicio, ¿Qué puedo cocinar?, Recetas, Comentarios, Mi despensa, Ingredientes, Mi perfil, Arquitectura
db/supabase_db.py      CRUD en Supabase
db/mongo_db.py         CRUD en MongoDB
db/integracion.py      Cruce de ambas bases
db/seguridad.py        Hash de contraseñas
config.py              Lectura segura de credenciales
.streamlit/config.toml Colores del tema
schema.sql             Tablas de Supabase
```
