from typing import cast

import wavelink
from discord.ext import commands

from src.app.client import Client
from src.helpers.embed import CustomEmbed
from src.infrastructure.database.repositories.guild_settings import (
    GuildSettingsRepository,
)


class AutoplayCommand(commands.Cog):
    """Componente que gestiona el modo de reproducción automática en la música.

    Permite a los usuarios activar o desactivar la reproducción automática de
    pistas relacionadas en los servidores donde el bot está presente.

    :param client: Instancia del cliente principal del bot.
    """

    def __init__(self, client: Client) -> None:
        self.client = client

    @commands.command(name="autoplay")
    async def autoplay(self, ctx: commands.Context, mode: str | None = None):
        """Muestra o cambia el modo de reproducción automática.

        :param ctx: Contexto del comando de Discord.
        :param mode: Modo de autoplay a activar.
        """
        guild = ctx.guild
        if guild is None:
            return

        # Obtener configuración del servidor
        repo = GuildSettingsRepository(self.client.db)
        settings = await repo.read(guild.id)
        if settings is None:
            settings = await repo.create(guild_id=guild.id)
        current_mode = settings.autoplay or "disabled"

        # Si no se proporciona modo, mostrar el actual
        if mode is None:
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.commands.music.autoplay.current",
                    mode=current_mode,
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
            return

        # Normalizar el modo introducido
        mode_lower = mode.lower()
        if mode_lower in ["true", "enabled", "on"]:
            new_mode = "enabled"
        elif mode_lower in ["partial", "p"]:
            new_mode = "partial"
        elif mode_lower in ["false", "disabled", "off"]:
            new_mode = "disabled"
        else:
            # Notificar si el modo es inválido
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.commands.music.autoplay.invalid",
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
            return

        # Actualizar configuración en la base de datos
        await repo.update(guild.id, autoplay=new_mode)

        # Actualizar el modo en el reproductor si está conectado
        if ctx.voice_client:
            player = cast(wavelink.Player, ctx.voice_client)
            if new_mode == "enabled":
                player.autoplay = wavelink.AutoPlayMode.enabled
            elif new_mode == "partial":
                player.autoplay = wavelink.AutoPlayMode.partial
            else:
                player.autoplay = wavelink.AutoPlayMode.disabled

        # Confirmar el cambio realizado
        await ctx.send(
            embed=await CustomEmbed.create(
                ctx,
                key="app.commands.music.autoplay.updated",
                mode=new_mode,
                user=ctx.author.display_name,
                footer_icon=ctx.author.display_avatar.url,
            )
        )
