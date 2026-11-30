import wavelink
from discord.ext import commands

from src.helpers.embed import CustomEmbed


class Pause(commands.Cog):
    """Componente que pausa la reproducción de música en Discord.

    Permite a los usuarios pausar temporalmente la pista actualmente reproducida.

    :param client: Instancia del cliente principal del bot.
    """

    def __init__(self, client):
        self.client = client

    @commands.command(name="pause")
    async def pause(self, ctx):
        """Pausa la reproducción de música actual.

        Detiene temporalmente la pista que está sonando.

        :param ctx: Contexto del comando de Discord.
        """
        # Verificar si el bot está conectado
        if ctx.voice_client is None:
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.commands.music.pause.not_connected",
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
            return
        player: wavelink.Player = ctx.voice_client

        # Verificar si hay algo reproduciéndose
        if not player.playing:
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.commands.music.pause.no_song_playing",
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
            return
        # Pausar el reproductor
        await player.pause(True)
        # Confirmar la pausa al usuario
        await ctx.send(
            embed=await CustomEmbed.create(
                ctx,
                key="app.commands.music.pause.paused",
                user=ctx.author.display_name,
                footer_icon=ctx.author.display_avatar.url,
            )
        )
