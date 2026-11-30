# Importaciones para logging y manejo de eventos de Discord
import logging

from discord.ext import commands

# Logger específico para mensajes del módulo
logger = logging.getLogger("discord")


class OnGuildJoin(commands.Cog):
    """Registra la incorporación del bot a un servidor.

    Este evento es disparado cuando el bot se une a un nuevo servidor,
    ya sea manualmente o a través de invitación.
    """

    def __init__(self, client):
        # Guardar referencia al cliente principal
        self.client = client

    @commands.Cog.listener()
    async def on_guild_join(self, guild):
        """EventHandler disparado cuando el bot se une a un servidor.

        Registra información importante del servidor para monitoreo:
        - Nombre del servidor
        - ID del servidor
        - Propietario del servidor
        - Número de miembros

        :param guild: Objeto de servidor de Discord donde se unió el bot.
        """
        logger.info(
            f'The bot joined server: "{guild.name}" (ID: {guild.id}, Owner: {guild.owner}, Members: {guild.member_count})'
        )
