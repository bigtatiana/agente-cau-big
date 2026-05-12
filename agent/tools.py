# agent/tools.py — Herramientas específicas del CAU de BiG Formación
# Generado por AgentKit

import os
import yaml
import logging
from datetime import datetime

logger = logging.getLogger("agentkit")


def cargar_info_negocio() -> dict:
    """Carga la configuración del negocio desde business.yaml."""
    try:
        with open("config/business.yaml", "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logger.error("config/business.yaml no encontrado")
        return {}


def esta_en_horario() -> bool:
    """Devuelve True si el CAU está en horario de atención (L-V 8:00-19:00)."""
    ahora = datetime.now()
    es_dia_laboral = ahora.weekday() < 5  # 0=lunes, 4=viernes
    es_horario = 8 <= ahora.hour < 19
    return es_dia_laboral and es_horario


def obtener_telefono_tutorizaciones() -> str:
    """Retorna el teléfono de tutorizaciones del negocio."""
    info = cargar_info_negocio()
    return info.get("negocio", {}).get("telefono_tutorizaciones", "[TELÉFONO_TUTORIZACIONES]")


def obtener_info_plataforma() -> dict:
    """Retorna URLs clave de la plataforma."""
    info = cargar_info_negocio()
    negocio = info.get("negocio", {})
    return {
        "url_plataforma": negocio.get("plataforma_url", "https://virtual.bigteam.es/login/login-image/"),
        "app_android": negocio.get("app_android", ""),
        "app_ios": negocio.get("app_ios", ""),
    }


def buscar_en_knowledge(consulta: str) -> str:
    """Busca información relevante en los archivos de /knowledge."""
    resultados = []
    knowledge_dir = "knowledge"

    if not os.path.exists(knowledge_dir):
        return ""

    for archivo in os.listdir(knowledge_dir):
        ruta = os.path.join(knowledge_dir, archivo)
        if archivo.startswith(".") or not os.path.isfile(ruta):
            continue
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                contenido = f.read()
                if consulta.lower() in contenido.lower():
                    resultados.append(f"[{archivo}]: {contenido[:500]}")
        except (UnicodeDecodeError, IOError):
            continue

    return "\n---\n".join(resultados) if resultados else ""


def registrar_incidencia(telefono: str, nombre: str, correo: str, descripcion: str, dispositivo: str) -> str:
    """Registra una incidencia del CAU en el log del sistema."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = (
        f"[{timestamp}] INCIDENCIA CAU\n"
        f"  Teléfono: {telefono}\n"
        f"  Nombre: {nombre}\n"
        f"  Correo: {correo}\n"
        f"  Dispositivo: {dispositivo}\n"
        f"  Descripción: {descripcion}\n"
        f"{'='*50}\n"
    )

    os.makedirs("logs", exist_ok=True)
    with open("logs/incidencias_cau.log", "a", encoding="utf-8") as f:
        f.write(log_entry)

    logger.info(f"Incidencia registrada para {telefono}: {descripcion[:50]}")
    return f"INC-{timestamp.replace(' ', '-').replace(':', '').replace('-', '')[:14]}"
