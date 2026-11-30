import asyncio

import wavelink
from discord.ext import commands

from src.helpers import metadata
from src.helpers.embed import CustomEmbed


class Queue(commands.Cog):
    """Gestiona la cola de reproducción y permite a los usuarios ver las pistas en espera.

    Este cog proporciona comandos para consultar el estado actual de la cola de reproducción
    y mostrar la lista de canciones pendientes con sus posiciones y títulos.
    
    :param client: Instancia del cliente principal del bot.
    """

    def __init__(self, client):
        self.client = client

    @commands.command(name="queue", aliases=["q"])
    async def queue(self, ctx):
        """Muestra la lista de canciones en la cola de reproducción.

        Lista todas las pistas pendientes con su posición (1-1) y título.
        Si la cola está vacía, muestra un mensaje correspondiente.

        :param ctx: Contexto del comando de Discord.
        """
        # Verificar si el bot está conectado a un canal de voz
        if ctx.voice_client is None:
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.commands.music.queue.not_connected",
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
            return
            
        player: wavelink.Player = ctx.voice_client

        # Verificar si la cola está vacía
        if player.queue.is_empty:
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.commands.music.queue.empty",
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
            return

        # Obtener lista de pistas en la cola
        tracks = list(player.queue)

        # Obtener metadatos de todas las canciones simultáneamente para evitar cuellos de botella
        info = await asyncio.gather(
            *(metadata.get_original_info(track.uri or "", track) for track in tracks)
        )

        # Formatear la lista de reproducción con numeración y formato limpio
        message = "\n".join(
            f"{index}. *{data.get('title', 'Título desconocido')}*"
            for index, data in enumerate(info, start=1)
        )

        # Enviar embed con la lista formateada
        await ctx.send(
            embed=await CustomEmbed.create(
                ctx,
                key="app.commands.music.queue.list",
                queue=message,
                user=ctx.author.display_name,
                footer_icon=ctx.author.display_avatar.url,
            )
        )
