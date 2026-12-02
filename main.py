# Punto de entrada principal del bot Discord Multifuncional
# Este archivo inicializa el bucle de eventos y arranca el cliente de Discord

import asyncio
import logging

import discord

# Importar el módulo de logging para inicializar los loggers
# El noqa evita advertencias de linting por import sin usar
import src.core.logging  # noqa
from src.app.client import Client
from src.core.config import Settings

logger = logging.getLogger(__name__)


async def main() -> None:
    # Cargar configuración desde variables de entorno (.env o sistema)
    # El noinspection suprime advertencias del IDE sobre el uso de argumentos
    # no explícitos en la inicialización de Settings
    settings = Settings()

    # Crear el contexto del cliente y conectar al servidor
    # El async with gestiona automáticamente el cierre de conexiones
    async with Client(settings) as client:
        try:
            await client.start(settings.discord_token.get_secret_value())
        except discord.LoginFailure:
            logger.critical(
                "No se pudo iniciar sesión en Discord. "
                "Comprueba que DISCORD_TOKEN sea válido."
            )
            raise SystemExit(1)


# Bloque principal que se ejecuta cuando el script se ejecuta directamente
# El try/except captura Ctrl+C para un cierre limpio
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
