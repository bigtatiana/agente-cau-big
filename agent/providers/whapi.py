# agent/providers/whapi.py — Adaptador para Whapi
# Generado por AgentKit

import os
import logging
import httpx
from fastapi import Request
from agent.providers.base import ProveedorWhatsApp, MensajeEntrante

logger = logging.getLogger("agentkit")


class ProveedorWhapi(ProveedorWhatsApp):
    """Proveedor de WhatsApp usando Whapi Cloud."""

    def __init__(self):
        self.token = os.getenv("WHAPI_TOKEN")
        self.channel_id = os.getenv("WHAPI_CHANNEL_ID")
        self.api_url = "https://gate.whapi.cloud"

    async def parsear_webhook(self, request: Request) -> list[MensajeEntrante]:
        """Parsea el payload JSON de Whapi."""
        try:
            body = await request.json()
        except Exception:
            return []

        mensajes = []
        for msg in body.get("messages", []):
            # Ignorar mensajes propios o que no sean de texto
            if msg.get("from_me", False):
                continue
            if msg.get("type") != "text":
                continue

            telefono = msg.get("from", "").replace("@s.whatsapp.net", "").replace("@g.us", "")
            texto = msg.get("text", {}).get("body", "")
            mensaje_id = msg.get("id", "")

            if not texto or not telefono:
                continue

            mensajes.append(MensajeEntrante(
                telefono=telefono,
                texto=texto,
                mensaje_id=mensaje_id,
                es_propio=False,
            ))

        return mensajes

    async def enviar_mensaje(self, telefono: str, mensaje: str) -> bool:
        """Envía mensaje via Whapi Cloud API."""
        if not self.token:
            logger.warning("WHAPI_TOKEN no configurado en .env")
            return False

        # Whapi espera el número en formato internacional sin + ni espacios
        numero = telefono.replace("+", "").replace(" ", "")
        destino = f"{numero}@s.whatsapp.net"

        url = f"{self.api_url}/messages/text"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }
        payload = {
            "to": destino,
            "body": mensaje,
        }

        async with httpx.AsyncClient(timeout=15) as client:
            try:
                r = await client.post(url, json=payload, headers=headers)
                if r.status_code not in (200, 201):
                    logger.error(f"Error Whapi: {r.status_code} — {r.text}")
                return r.status_code in (200, 201)
            except Exception as e:
                logger.error(f"Excepción enviando mensaje Whapi: {e}")
                return False
