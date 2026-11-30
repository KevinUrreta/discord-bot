# Importaciones para tipado y Discord
from typing import Any

import discord
from discord.ext import commands

# Importar sistema de traducción internacionalizada
from src.i18n.translate import i18n


class CustomEmbed:
    """Herramienta para crear embeds de Discord con traducciones internacionalizadas.

    Gestiona la creación de embeds con soporte de i18n y formateo de valores dinámicos.
    Los embeds son tarjetas visuales atractivas en Discord que pueden contener
    títulos, descripciones, campos y más.
    """

    @staticmethod
    async def _format_value(value: Any, kwargs: dict) -> Any:
        """Formatea valores dinámicos en plantillas de texto.

        Soporta formateo recursivo de strings, listas y diccionarios.

        :param value: Valor a formatear (string, lista, dict o cualquier otro tipo).
        :param kwargs: Argumentos de formateo pasados a str.format().
        :return: Valor formateado o el valor original si no puede formatearse.
        """
        # Si es un string, intentar formatear con los kwargs proporcionados
        if isinstance(value, str):
            try:
                return value.format(**kwargs)
            except KeyError:
                # Si faltan claves, devolver el string sin formatear
                return value
        # Si es una lista, formatear recursivamente cada elemento
        if isinstance(value, list):
            return [await CustomEmbed._format_value(item, kwargs) for item in value]
        # Si es un dict, formatear recursivamente cada valor
        if isinstance(value, dict):
            return {
                k: await CustomEmbed._format_value(v, kwargs) for k, v in value.items()
            }
        # Otros tipos se devuelven sin cambios
        return value

    @classmethod
    async def create(
        cls,
        target: commands.Context | discord.Guild | None,
        key: str,
        *,
        thumbnail: str | None = None,
        timestamp: bool = True,
        color: discord.Color = discord.Color.purple(),
        client: discord.Client | None = None,
        **kwargs,
    ) -> discord.Embed:
        """Crea un embed de Discord a partir de una clave de traducción.

        Este método centraliza la creación de todos los embeds del bot,
        asegurando consistencia visual y soporte de idiomas.

        :param target: Contexto o guild para determinar el idioma de traducción.
        :param key: Clave de traducción del embed desde i18n/locales/*.json.
        :param thumbnail: URL de la miniatura opcional para el embed.
        :param timestamp: Agregar timestamp actual al embed (por defecto True).
        :param color: Color del embed (por defecto púrpura).
        :param client: Cliente de Discord opcional para obtener configuraciones.
        :param kwargs: Valores adicionales para formateo de plantillas.
        :return: El embed de Discord creado listo para enviar.
        :raises ValueError: Si la clave de traducción no existe o tiene formato inválido.
        """

        # Obtener datos traducidos (string o dict estructurado)
        raw_data = await i18n(target, key, client=client, **kwargs)

        # Verificar que la traducción exista
        if isinstance(raw_data, str) and raw_data == key:
            raise ValueError(f"Embed translation '{key}' does not exist.")

        # Si es un string simple, convertir a dict con solo descripción
        if isinstance(raw_data, str):
            data = {"description": raw_data}
        else:
            # Formatear valore recursivamente si es estructura compleja
            data = await cls._format_value(raw_data, kwargs)

        # Validar que la estructura sea válida para un embed
        if not isinstance(data, dict):
            raise ValueError(
                f"Embed translation '{key}' must be a dictionary or object structure."
            )

        # Crear el embed base con título, descripción y color
        embed = discord.Embed(
            title=data.get("title"),
            description=data.get("description"),
            color=color,
        )

        # Agregar timestamp si está habilitado
        if timestamp:
            embed.timestamp = discord.utils.utcnow()
        if thumbnail:
            embed.set_thumbnail(url=thumbnail)

        # Agregar campos si están definidos
        fields = data.get("fields")
        if fields and isinstance(fields, list):
            for field in fields:
                embed.add_field(
                    name=field.get("name", ""),
                    value=field.get("value", ""),
                    inline=field.get("inline", False),
                )

        # Configurar pie del embed (footer)
        footer_data = data.get("footer")
        if footer_data:
            if isinstance(footer_data, str):
                # Footer simple solo con texto
                embed.set_footer(text=footer_data)
            elif isinstance(footer_data, dict):
                # Footer con texto e icono
                embed.set_footer(
                    text=footer_data.get("text"),
                    icon_url=footer_data.get("icon_url") or kwargs.get("footer_icon"),
                )

        return embed
