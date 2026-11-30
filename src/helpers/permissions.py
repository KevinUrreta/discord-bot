import discord
from discord.ext import commands

from src.core.exceptions import ManageGuildRequired, ManageMessagesRequired


def has_manage_messages():
    """Verificador de permisos para gestionar mensajes en un canal.

    :return: Decorador de comando que verifica permisos de manage_messages.
    """

    async def predicate(ctx) -> bool:
        # Verificar que el autor sea miembro y tenga el permiso manage_messages
        if (
            not isinstance(ctx.author, discord.Member)
            or not ctx.author.guild_permissions.manage_messages
        ):
            # Levantar excepción si no tiene permisos necesarios
            raise ManageMessagesRequired()

        return True

    return commands.check(predicate)


def has_manage_guild():
    """Verificador de permisos para gestionar el servidor.

    :return: Decorador de comando que verifica permisos de manage_guild.
    """

    async def predicate(ctx) -> bool:
        # Verificar que el autor sea miembro y tenga el permiso manage_guild
        if (
            not isinstance(ctx.author, discord.Member)
            or not ctx.author.guild_permissions.manage_guild
        ):
            # Levantar excepción si no tiene permisos de administración del servidor
            raise ManageGuildRequired()

        return True

    return commands.check(predicate)
