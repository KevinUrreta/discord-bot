# Importaciones para logging y manejo de eventos de Discord
import logging

from discord.ext import commands

# Logger específico para mensajes del módulo
logger = logging.getLogger("discord")


class OnReady(commands.Cog):
    """Registra que el bot terminó de inicializarse y está listo para operar.

    Este evento es disparado una vez cuando el bot se conecta correctamente
    a Discord y ha cargado todos los Cogs necesarios.
    """

    def __init__(self, client):
        # Guardar referencia al cliente principal
        self.client = client

    @commands.Cog.listener()
    async def on_ready(self):
        """EventHandler disparado cuando el bot está listo para recibir comandos y eventos.

        Imprime un mensaje de log indicando que la conexión fue exitosa.
        Este es un punto de verificación importante para monitorear.
        """
        logger.info("Bot initialized successfully and ready to operate")
