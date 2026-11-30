# Configuración del logging del bot Discord
# Este módulo configura los loggers para salida a consola y archivo
import logging

import discord
from discord.ext import commands

# Importar configuración y utilidades
from src.core.config import Settings
from src.core.loader import load_module
from src.helpers.prefix import get_prefix
from src.infrastructure.database.connection import Database
from src.infrastructure.lavalink.connection import Lavalink

# Logger específico para el módulo discord
logger = logging.getLogger("discord")


class Client(commands.Bot):
    """Cliente principal del bot, extendiendo la funcionalidad de commands.Bot.

    Gestiona la conexión a la base de datos, la carga de módulos (Cogs)
    y la integración con Lavalink.

    :param settings: Configuración de la aplicación.
    """

    def __init__(self, settings: Settings) -> None:
        # Guardar referencia a la configuración para uso posterior
        self.settings = settings
        # Crear instancia de la base de datos con la URL de conexión
        self.db = Database(url=settings.postgres_url)

        # Inicializar el bot base con todas las intents habilitadas
        # Esto permite recibir todos los eventos de Discord
        super().__init__(
            command_prefix=get_prefix,  # Prefijo dinámico basado en guild
            intents=discord.Intents.all(),  # Todas las intents para capturar eventos
            enable_debug_events=True,  # Habilitar eventos de depuración
        )

    async def setup_hook(self) -> None:
        # Crear tablas de la base de datos si no existen
        # Esto se ejecuta automáticamente al iniciar el bot
        await self.db.create_tables()
        # Cargar todos los módulos (Cogs) dinámicamente desde app/commands y app/events
        await load_module(self)
        # Conectar al nodo Lavalink para reproducción de música
        await Lavalink.connect_lavalink(self)

    async def close(self) -> None:
        # Cerrar el cliente Discord de manera limpia
        try:
            await super().close()
        # Finalmente, cerrar la conexión a la base de datos
        finally:
            await self.db.close()

    async def on_ready(self) -> None:
        # Evento disparado cuando el bot se conecta correctamente a Discord
        # Imprime el nombre del bot y el número discriminator
        logger.info(f"Logged in as {self.user}#{self.user.discriminator}")
