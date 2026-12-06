"""Generación automática de recetas con IA (capa gratuita).

Usa cualquier API compatible con OpenAI (`/chat/completions`). Por defecto
Google Gemini (gratis con una API key de Google AI Studio). También sirve Groq
u otro proveedor cambiando solo variables de entorno:

  AI_API_KEY   (obligatoria) tu clave
  AI_BASE_URL  (opcional) por defecto https://generativelanguage.googleapis.com/v1beta/openai
  AI_MODEL     (opcional) por defecto gemini-flash-latest

Privacidad: a la IA SOLO se le envían nombres de ingredientes, nada personal.
"""
import json
import re
import time

import requests

from config import exigir_secret, get_secret

URL_POR_DEFECTO = "https://generativelanguage.googleapis.com/v1beta/openai"
MODELO_POR_DEFECTO = "gemini-flash-latest"
NIVELES = ("fácil", "media", "difícil")
MODELOS_RESPALDO = ["gemini-flash-lite-latest"] 
ESPERAS = (2, 5)  


class ErrorIA(Exception):
    """Error con mensaje listo para mostrar al usuario."""


def construir_prompt(ingredientes: list[str], cantidad: int, tipo_comida: str) -> str:
    lista = ", ".join(ingredientes)
    tipo = "" if tipo_comida == "cualquiera" else f" Las recetas deben ser de tipo: {tipo_comida}."
    return (
        f"Eres un chef. Inventa {cantidad} recetas distintas, fáciles y realistas en español de México, "
        f"que aprovechen principalmente estos ingredientes que la persona tiene en casa: {lista}.{tipo}\n"
        "Reglas:\n"
        "- Puedes agregar pocos ingredientes básicos extra (sal, aceite, agua, pimienta).\n"
        "- Cuando uses un ingrediente de la lista, escribe su nombre EXACTAMENTE igual que en la lista.\n"
        "- Las cantidades son números (ej. 2, 150) o texto corto como 'al gusto'.\n"
        "Responde ÚNICAMENTE con JSON válido, sin texto adicional, con esta forma:\n"
        '{"recetas":[{"nombre":"...","tiempo_min":20,"dificultad":"fácil|media|difícil",'
        '"etiquetas":["rápido"],"ingredientes":[{"nombre":"...","cantidad":2}],'
        '"pasos":["...","..."]}]}'
    )


def extraer_json(texto: str) -> dict:
    """Obtiene el objeto JSON aunque la IA lo envuelva en ```json ... ```."""
    limpio = re.sub(r"^```(?:json)?\s*|\s*```$", "", texto.strip(), flags=re.IGNORECASE)
    try:
        return json.loads(limpio)
    except json.JSONDecodeError:
        inicio, fin = limpio.find("{"), limpio.rfind("}")
        if inicio == -1 or fin <= inicio:
            raise ErrorIA("La IA no devolvió un formato válido. Intenta de nuevo.") from None
        try:
            return json.loads(limpio[inicio : fin + 1])
        except json.JSONDecodeError:
            raise ErrorIA("La IA devolvió un JSON dañado. Intenta de nuevo.") from None


def normalizar_recetas(datos: dict) -> list[dict]:
    """Valida y limpia lo que devolvió la IA para guardarlo en MongoDB."""
    recetas = []
    for r in datos.get("recetas", []) if isinstance(datos, dict) else []:
        if not isinstance(r, dict):
            continue
        nombre = str(r.get("nombre", "")).strip()
        ingredientes = []
        for i in r.get("ingredientes", []):
            if isinstance(i, dict) and str(i.get("nombre", "")).strip():
                cantidad = i.get("cantidad", "")
                if not isinstance(cantidad, (int, float, str)):
                    cantidad = str(cantidad)
                ingredientes.append({"nombre": str(i["nombre"]).strip().lower(), "cantidad": cantidad})
        pasos = [str(p).strip() for p in r.get("pasos", []) if str(p).strip()]
        if not nombre or not ingredientes or not pasos:
            continue  # receta incompleta: se descarta
        try:
            tiempo = max(1, int(r.get("tiempo_min", 20)))
        except (TypeError, ValueError):
            tiempo = 20
        dificultad = str(r.get("dificultad", "fácil")).strip().lower()
        recetas.append(
            {
                "nombre": nombre,
                "tiempo_min": tiempo,
                "dificultad": dificultad if dificultad in NIVELES else "fácil",
                "etiquetas": [str(e).strip().lower() for e in r.get("etiquetas", []) if str(e).strip()],
                "ingredientes": ingredientes,
                "pasos": pasos,
                "origen": "ia",
            }
        )
    return recetas


def _detalle(resp) -> str:
    """Mensaje de error que devolvió el proveedor (recortado), si lo hay."""
    try:
        return str(resp.json()["error"]["message"])[:200]
    except Exception:  # noqa: BLE001
        return ""


def _modelos() -> list[str]:
    """Modelo elegido por el usuario primero y luego los de respaldo (sin repetir)."""
    lista = [get_secret("AI_MODEL"), MODELO_POR_DEFECTO, *MODELOS_RESPALDO]
    return list(dict.fromkeys(m for m in lista if m))


def generar_recetas(ingredientes: list[str], cantidad: int = 3, tipo_comida: str = "cualquiera") -> list[dict]:
    if not ingredientes:
        raise ErrorIA("Tu despensa está vacía: agrega ingredientes primero.")
    clave = get_secret("AI_API_KEY")
    if not clave:
        exigir_secret("AI_API_KEY")  # lanza el mensaje estándar de variable faltante
    base = (get_secret("AI_BASE_URL") or URL_POR_DEFECTO).rstrip("/")
    prompt = construir_prompt(ingredientes, cantidad, tipo_comida)

    ultimo_error = ErrorIA("No se pudo generar recetas. Intenta de nuevo.")
    for modelo in _modelos():
        for intento in range(len(ESPERAS) + 1):
            try:
                resp = requests.post(
                    f"{base}/chat/completions",
                    headers={"Authorization": f"Bearer {clave}", "Content-Type": "application/json"},
                    json={"model": modelo, "messages": [{"role": "user", "content": prompt}], "temperature": 0.8},
                    timeout=60,
                )
            except requests.RequestException as e:
                ultimo_error = ErrorIA(f"No se pudo contactar a la IA: {e}")
                if intento < len(ESPERAS):
                    time.sleep(ESPERAS[intento])
                    continue
                break

            if resp.status_code in (401, 403):  # la clave está mal: no sirve reintentar
                raise ErrorIA("La API key de la IA no es válida o no tiene permiso. Revisa AI_API_KEY.")
            if resp.status_code == 404:  # este modelo no existe: probar el siguiente
                ultimo_error = ErrorIA(f"El modelo '{modelo}' no existe. Cambia AI_MODEL por uno disponible.")
                break
            if resp.status_code in (429, 500, 502, 503, 504):  # temporal: reintentar
                if resp.status_code == 429:
                    ultimo_error = ErrorIA("Se alcanzó el límite gratuito de la IA. Espera un minuto e intenta de nuevo.")
                else:
                    ultimo_error = ErrorIA(
                        f"Los servidores de la IA están saturados (error {resp.status_code}). "
                        "Ya se reintentó varias veces; prueba de nuevo en un minuto."
                    )
                if intento < len(ESPERAS):
                    time.sleep(ESPERAS[intento])
                    continue
                break
            if not resp.ok:
                detalle = _detalle(resp)
                raise ErrorIA(f"La IA respondió con error {resp.status_code}." + (f" {detalle}" if detalle else ""))

            try:
                texto = resp.json()["choices"][0]["message"]["content"]
            except (KeyError, IndexError, ValueError, TypeError) as e:
                raise ErrorIA("La IA devolvió una respuesta inesperada.") from e
            recetas = normalizar_recetas(extraer_json(texto))
            if not recetas:
                raise ErrorIA("La IA no generó recetas completas. Intenta de nuevo.")
            return recetas
    raise ultimo_error