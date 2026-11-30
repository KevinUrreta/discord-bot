# Importaciones para comandos de voz y Wavelink
import wavelink
from discord.ext import commands

from src.app.client import Client


class Join(commands.Cog):
    """Componente que permite conectar al bot a un canal de voz.

    Permite a los usuarios invitar al bot al canal de voz donde se encuentran.
    Utiliza Wavelink.Player para la gestión de audio.
    """

    def __init__(self, client: Client) -> None:
        # Guardar referencia al cliente principal
        self.client = client

    @commands.command(name="join")
    async def join(self, ctx):
        """Conecta al bot al canal de voz del autor del comando.

        Si el bot ya está en otro canal, lo mueve al canal del autor.
        El bot crea un nuevo Wavelink.Player para manejar la reproducción audio.

        :param ctx: Contexto del comando de Discord que contiene información
                   sobre el canal de voz del autor.
        """
        # Verificar que el autor del comando esté en un canal de voz
        if ctx.author.voice is None:
            return

        # Obtener el canal de voz del autor
        channel = ctx.author.voice.channel

        # Si el bot no está conectado a ningún canal
        if ctx.voice_client is None:
            # Conectar e crear un nuevo Player de Wavelink
            await channel.connect(cls=wavelink.Player)
            return

        # Si el bot está en un canal diferente al del autor
        if ctx.voice_client.channel != channel:
            # Mover al bot al nuevo canal
            await ctx.voice_client.move_to(channel)
