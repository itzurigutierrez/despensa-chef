import streamlit as st

import ui

ui.encabezado("Arquitectura del proyecto", "Qué dato vive en cada base de datos y por qué.")

st.graphviz_chart(
    """
    digraph {
        rankdir=LR; bgcolor="transparent";
        node [shape=box, style="rounded,filled", fontname="Helvetica", color="#5C7A61", fillcolor="#EFE8DC", fontcolor="#233025"];
        edge [color="#5C7A61", fontname="Helvetica", fontcolor="#233025", fontsize=10];
        Usuario -> "Streamlit (Python)";
        "Streamlit (Python)" -> "Supabase (PostgreSQL)" [label="supabase-py\\nSUPABASE_URL + SUPABASE_KEY"];
        "Streamlit (Python)" -> "MongoDB Atlas" [label="pymongo\\nMONGO_URI"];
        "Supabase (PostgreSQL)" [fillcolor="#A3B899"];
        "MongoDB Atlas" [fillcolor="#D48C70"];
    }
    """
)

c1, c2 = st.columns(2)
with c1:
    with ui.tarjeta("arq_supabase"):
        st.markdown(
            "- `usuarios` (cuentas con contraseña hasheada)\n- `ingredientes`\n- `despensa`\n\n"
            "**Por qué:** son datos estructurados con relaciones (la despensa une usuarios e "
            "ingredientes), tipos definidos, llaves foráneas e integridad."
        )
with c2:
    with ui.tarjeta("arq_mongo"):
        st.markdown(
            "- `recetas`\n- `comentarios`\n\n"
            "**Por qué:** cada receta tiene pasos e ingredientes de longitud variable y los "
            "comentarios crecen sin parar; el modelo de documentos evita tablas intermedias."
        )

with ui.tarjeta("arq_integracion"):
    st.markdown(
        "- **¿Qué puedo cocinar?** lee la despensa del usuario en Supabase, las recetas en MongoDB "
        "y las cruza por nombre de ingrediente.\n"
        "- **Generar recetas con IA** lee la despensa en Supabase, pide recetas a una IA gratuita (Gemini) "
        "y las guarda en MongoDB.\n"
        "- **Comentarios** toma el usuario de Supabase y guarda el comentario en MongoDB.\n"
        "- **Inicio** muestra datos de ambas bases en una sola pantalla."
    )

with ui.tarjeta("arq_seguridad"):
    st.markdown(
        "- Credenciales en variables de entorno (`.env` local, *Secrets* en la nube); el `.env` está en `.gitignore`.\n"
        "- Supabase con Row Level Security activado; la app usa la Secret key solo en el servidor.\n"
        "- Contraseñas guardadas con PBKDF2-HMAC-SHA256, sal aleatoria y 200,000 iteraciones (nunca en texto plano)."
    )
