import requests
import os
import json
import traceback

#Incluir el un ciclo for dentro de las funciones para que se actulice tambien el fomrulario de contrastación

# 12052552 Entrega de proyectos

FORM_URL = "https://api.connecteam.com/forms/v1/forms/15540738"


def get_current_options(headers, questions_id):
    """Retorna {id_pregunta: opciones actuales} de las preguntas indicadas."""

    response = requests.get(FORM_URL, headers=headers, timeout=60)
    response.raise_for_status()
    options = {}

    # Las preguntas pueden venir anidadas dentro de secciones
    def walk(node):
        if isinstance(node, dict):
            if node.get("questionId") in questions_id:
                options[node["questionId"]] = {a["text"] for a in node["allAnswers"]}
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(response.json())
    return options


def add_new_options(API_KEY, assets_name):
    """
    Agrega los puntos que falten en cada pregunta "Punto de monitoreo".
    Retorna True si todas las preguntas quedaron completas.
    """

    id_question = ["9d7a30fa-d3ee-c639-7b6f-60be1103c7cc", "da9ff9dd-2773-824a-fbe3-70d5fa33a8fd","e9693a06-d584-29e9-cf4a-07ffbe32f506", "29720501-2fe2-1163-375a-87ee17edf252"]

    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "X-API-KEY": API_KEY
    }

    try:
        current = get_current_options(headers, id_question)
    except Exception as e:
        print(f"Error al leer el formulario de Connecteam, no se agregó nada: {e}")
        return False

    ok = True
    for id in id_question:
        if id not in current:
            print(f"Error: la pregunta {id} no está en el formulario de Connecteam")
            ok = False
            continue

        missing = [name for name in dict.fromkeys(assets_name) if name not in current[id]]
        if not missing:
            print(f"Sin opciones nuevas para la pregunta {id} en Connecteam")
            continue

        payload = { "dropdownOptions": [{ "value": name } for name in missing] }

        try:
            response = requests.post(f"{FORM_URL}/questions/{id}", json=payload, headers=headers, timeout=60)
        except requests.RequestException as e:
            print(f"Error de conexión en la pregunta {id} de Connecteam: {e}")
            ok = False
            continue

        if response.ok:
            print(f"Opciones agregadas exitosamente en Connecteam (pregunta {id}):")
            for choice in missing:
                print(f"   - {choice}")
        else:
            print(f"Error en la pregunta {id} de Connecteam: {response.status_code} {response.text}")
            ok = False

    return ok
