"""Módulo para la gestión del prefijo de comandos por servidor.

Este módulo contiene la lógica para obtener el prefijo dinámico que el bot
utiliza para responder a comandos en cada servidor, permitiendo
personalización por comunidad.
"""

# Importaciones de Discord.py y repositorio de configuraciones
import discord

from src.infrastructure.database.repositories.guild_settings import (
    GuildSettingsRepository,
)


async def get_prefix(client, message: discord.Message) -> str:
    """Obtiene el prefijo del bot para un mensaje.

    El prefijo puede ser personalizado por servidor. Soporta menciones
    como prefijo (ej: <@123456789>).

    :param client: Instancia del cliente de Discord.
    :param message: Mensaje recibido para determinar el contexto.
    :return: Prefijo configurado para el servidor (o "!" por defecto).
    """
    # Si el mensaje es un DM, usar prefijo por defecto
    if not message.guild:
        return "!"

    # Obtener configuración del servidor desde la base de datos
    repo = GuildSettingsRepository(client.db)
    settings = await repo.read(message.guild.id)

    # Si no hay configuración, usar prefijo por defecto
    if settings is None:
        return "!"

    # Soporte para mención del bot como prefijo (<@user_id> o <@!user_id>)
    if settings.prefix == "<" and message.content.startswith("<@"):
        # Devolver carácter nulo para que Discord ignore la mención
        return "\0"

    # Devolver prefijo configurado o el predeterminado
    if settings and settings.prefix:
        return settings.prefix
    else:
        return "!"
