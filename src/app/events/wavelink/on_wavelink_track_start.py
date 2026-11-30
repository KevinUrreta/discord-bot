import logging

import discord
import wavelink
from discord.ext import commands

from src.helpers import metadata
from src.helpers.embed import CustomEmbed
from src.helpers.formatting import format_duration
from src.infrastructure.database.repositories.guild_settings import (
    GuildSettingsRepository,
)

logger = logging.getLogger("discord")


class OnWavelinkTracksStart(commands.Cog):
    """Sincroniza el volumen y la reproducción automática con los ajustes del servidor y anuncia la pista actual.

    :param client: Instancia del cliente principal del bot.
    """

    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_wavelink_track_start(
        self, payload: wavelink.TrackStartEventPayload
    ) -> None:
        """Sincroniza los ajustes de música y anuncia la pista en reproducción en el canal asociado.

        :param payload: Datos del evento de Wavelink asociados a la pista.
        """
        player: wavelink.Player | None = payload.player

        if player is None:
            return

        # Determinar el canal donde anunciar la canción
        channel = getattr(player, "home", None)
        if not channel or not isinstance(channel, discord.abc.Messageable):
            return

        guild: discord.Guild | None = player.guild
        if guild is None:
            return

        # Evitar anunciar si está en modo bucle de una sola canción
        queue = player.queue
        if (
            queue.mode == wavelink.QueueMode.loop
            and queue.loaded is not None
            and queue.loaded == payload.track
        ):
            return

        # Sincronizar ajustes de volumen y autoplay desde la base de datos
        try:
            repo = GuildSettingsRepository(self.client.db)
            settings = await repo.read(guild.id)

            if settings and settings.volume is not None:
                await player.set_volume(settings.volume)

            autoplay_mode = (
                settings.autoplay.lower()
                if settings and settings.autoplay
                else "disabled"
            )

            # Aplicar modo de reproducción automática
            if autoplay_mode == "enabled":
                player.autoplay = wavelink.AutoPlayMode.enabled
            elif autoplay_mode == "partial":
                player.autoplay = wavelink.AutoPlayMode.partial
            else:
                player.autoplay = wavelink.AutoPlayMode.disabled

        except Exception:
            # Log de errores durante la sincronización
            logger.exception("Error synchronizing music settings.")

        # Obtener información de la pista para el embed
        track: wavelink.Playable = payload.track
        data = await metadata.get_original_info(track.uri or "", track)

        track_extras = dict(track.extras)
        author_name = track_extras.get("author_name", self.client.user.name)
        author_avatar = track_extras.get(
            "author_avatar", self.client.user.display_avatar.url
        )

        # Enviar embed con información de la pista actual
        await channel.send(
            embed=await CustomEmbed.create(
                guild,
                key="app.commands.music.play.now_playing",
                client=self.client,
                thumbnail=data.get("thumbnail"),
                url=track.uri or data.get("uri") or "",
                title=data.get("title", "Título desconocido"),
                duration=format_duration(track.length),
                views=data.get("views", "N/A"),
                queue=player.queue.count,
                user=author_name,
                footer_icon=author_avatar,
            )
        )
