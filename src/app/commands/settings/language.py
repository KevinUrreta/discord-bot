from discord.ext import commands

from src.core.exceptions import ManageGuildRequired
from src.helpers import permissions
from src.helpers.embed import CustomEmbed
from src.i18n.translate import translator
from src.infrastructure.database.repositories.guild_settings import (
    GuildSettingsRepository,
)


class Language(commands.Cog):
    """Componente que gestiona la configuración de idioma del bot por servidor.

    Permite a los administradores personalizar el idioma del bot de forma
    global dentro de su comunidad.

    :param client: Instancia del cliente principal del bot.
    """

    def __init__(self, client):
        self.client = client

    @permissions.has_manage_guild()
    @commands.command(name="language", aliases=["lang"])
    async def language(
        self, ctx: commands.Context, language: str | None = None
    ) -> None:
        """Consulta o modifica el idioma del servidor.

        :param ctx: Contexto del comando de Discord.
        :param language: Código del idioma al que se quiere cambiar; si está vacío, consulta el actual.
        """

        # Obtener el servidor actual
        guild = ctx.guild
        if guild is None:
            return

        # Leer configuración del servidor
        repo = GuildSettingsRepository(self.client.db)
        settings = await repo.read(guild.id)
        if settings is None:
            # Crear configuración por defecto si no existe
            settings = await repo.create(guild_id=guild.id)
        current = settings.language

        # Si no se proporciona idioma, mostrar el actual y los soportados
        if language is None:
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.commands.settings.language.current_language",
                    language=current,
                    supported=translator.get_supported_languages(),
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
            return

        # Normalizar el código de idioma recibido
        normalized = translator.normalize(language)

        # Si el idioma no es soportado, avisar al usuario
        if normalized is None:
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.commands.settings.language.not_supported",
                    err=language,
                    supported=translator.get_supported_languages(),
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
            return

        # Actualizar el idioma en la base de datos
        await repo.update(guild.id, language=normalized)
        # Confirmar el cambio
        await ctx.send(
            embed=await CustomEmbed.create(
                ctx,
                key="app.commands.settings.language.set_language",
                language=normalized,
                user=ctx.author.display_name,
                footer_icon=ctx.author.display_avatar.url,
            )
        )

    async def cog_command_error(self, ctx, error):
        if isinstance(error, commands.CommandInvokeError):
            error = error.original
        if isinstance(error, ManageGuildRequired):
            await ctx.send(
                embed=await CustomEmbed.create(
                    ctx,
                    key="app.errors.command.missing_permissions",
                    user=ctx.author.display_name,
                    footer_icon=ctx.author.display_avatar.url,
                )
            )
