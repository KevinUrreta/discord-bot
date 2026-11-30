import asyncio
import logging

import discord
import wavelink
from discord.ext import commands

from src.helpers.embed import CustomEmbed

DELAY = 60
logger = logging.getLogger("discord")


class OnWavelinkTrackEnd(commands.Cog):
    """Gestiona el fin de las pistas y la inactividad del reproductor.

    Continúa la reproducción de la cola cuando corresponde y desconecta el
    reproductor tras un periodo de inactividad, notificando al canal asociado.

    :param client: Instancia del cliente principal del bot.
    """

    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_wavelink_track_end(
        self, payload: wavelink.TrackEndEventPayload
    ) -> None:
        """Continúa la reproducción o desconecta al finalizar una pista.

        :param payload: Datos del evento de finalización de pista de Wavelink.
        """
        player: wavelink.Player | None = payload.player

        # Validar que existe el reproductor y el canal asociado
        if player is None or player.channel is None:
            return

        guild = player.guild
        # Verificar si se solicitó detener la música explícitamente
        stop_requested = getattr(player, "stop_requested", False)

        if stop_requested:
            player.stop_requested = False

        # Si no se solicitó parar y hay autoplay, dejar que el nodo maneje la siguiente canción
        if not stop_requested and player.autoplay != wavelink.AutoPlayMode.disabled:
            return

        queue = player.queue

        # Manejar el modo bucle (loop)
        if not stop_requested and queue.mode == wavelink.QueueMode.loop:
            # Si hay una pista cargada y el reproductor no está activo, volver a reproducir
            if queue.loaded is not None and not player.playing:
                await player.play(queue.get())
                return

            # Desactivar bucle si no hay canción cargada y la cola está vacía
            if queue.loaded is None and queue.is_empty:
                queue.mode = wavelink.QueueMode.normal

        # Si hay canciones en cola, reproducir la siguiente
        if not stop_requested and not queue.is_empty and not player.playing:
            await player.play(queue.get())
            return

        # Si la cola está vacía, esperar un tiempo antes de desconectar por inactividad
        if queue.is_empty and queue.mode == wavelink.QueueMode.normal:
            text_channel = getattr(player, "home", None)

            # Esperar DELAY segundos antes de comprobar inactividad
            await asyncio.sleep(DELAY)

            # Comprobar si el bot ha empezado a reproducir algo nuevo durante la espera
            if (
                player.channel is None
                or player.playing
                or player.current is not None
                or not player.queue.is_empty
                or player.queue.mode != wavelink.QueueMode.normal
            ):
                return

            # Desconectar si el bot sigue inactivo
            await player.disconnect()

            if text_channel is None or not isinstance(
                text_channel, discord.abc.Messageable
            ):
                return

            # Notificar la desconexión por inactividad
            await text_channel.send(
                embed=await CustomEmbed.create(
                    guild,
                    key="app.events.wavelink.idle_disconnect",
                    client=self.client,
                )
            )
