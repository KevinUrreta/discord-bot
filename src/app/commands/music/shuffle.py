import wavelink
from discord.ext import commands

from src.helpers.embed import CustomEmbed


class Shuffle(commands.Cog):
    """Componente que permite mezclar la cola de reproducción del bot en Discord.

    Permite a los usuarios aleatorizar el orden de las pistas en la cola de música.

    :param client: Instancia del cliente principal del bot.
    """

    def __init__(self, client):
        self.client = client

    @commands.command(name="shuffle")
    async def shuffle(self, ctx):
        """Mezcla aleatoriamente las pistas de la cola de reproducción.

        Cambia el orden de las canciones pendientes de forma aleatoria.

        :param ctx: Contexto del comando de Discord.
        """
        # Verificar si el bot está conectado
        if ctx.voice_client is None:
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.commands.music.shuffle.not_connected",
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
            return
        player: wavelink.Player = ctx.voice_client

        # Verificar si hay suficientes canciones para mezclar
        if player.queue.count < 2:
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.commands.music.shuffle.not_enough_songs",
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
            return
        # Mezclar la cola
        player.queue.shuffle()
        # Confirmar la mezcla al usuario
        await ctx.send(
            embed=await CustomEmbed.create(
                ctx,
                key="app.commands.music.shuffle.shuffled",
                user=ctx.author.display_name,
                footer_icon=ctx.author.display_avatar.url,
            )
        )
