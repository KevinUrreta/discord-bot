# Importaciones para carga dinámica de módulos
import importlib
import logging
from collections import defaultdict
from pathlib import Path
from typing import TypedDict

from discord.ext import commands

# Logger específico para mensajes del módulo
logger = logging.getLogger("discord")


class LoadStats(TypedDict):
    # Estadísticas de carga de módulos
    total: int  # Total de archivos encontrados
    loaded: int  # Archivos cargados exitosamente
    failed: list[tuple[str, str, Exception]]  # Archivos que fallaron con error


async def load_module(client) -> None:
    """Carga dinámicamente los módulos de comandos, eventos y tareas.

    Recorre las carpetas de la aplicación y carga todos los Cogs definidos
    en los módulos Python encontrados. Este sistema permite agregar nuevos
    comandos, eventos y tareas simplemente creando archivos Python sin
    modificar el código existente.

    Arquitectura:
        - commands/: Comandos de texto e interactivos
        - events/: Eventos de Discord (on_message, on_guild_join, etc.)
        - tasks/: Tareas programadas (sync_data, etc.)

    :param client: Instancia del cliente de Discord para registrar los Cogs.
    """
    # Ruta base del proyecto para localizar módulos
    base_path = Path(__file__).resolve().parent.parent

    # Diccionario para almacenar estadísticas de carga por categoría
    # Usa defaultdict para inicializar con valores por defecto
    categories: dict[tuple[str, str], LoadStats] = defaultdict(
        lambda: {"total": 0, "loaded": 0, "failed": []}
    )

    # Recorrer cada tipo de módulo a cargar
    for cog_type in ("commands", "events", "tasks"):
        cog_path = base_path / "app" / cog_type

        # Saltar si la carpeta no existe
        if not cog_path.exists():
            continue

        # Buscar todos los archivos .py recursivamente
        for file in cog_path.rglob("*.py"):
            # Saltar archivos privados (empiezan con _)
            if file.name.startswith("_"):
                continue

            # Obtener el nombre de la categoría (subcarpeta)
            category = file.parent.name
            key: tuple[str, str] = (cog_type, category)
            categories[key]["total"] += 1

            # Construir el path de importación del módulo
            relative_path = file.relative_to(base_path.parent)
            module_path = ".".join(relative_path.with_suffix("").parts)

            try:
                # Importar el módulo dinámicamente
                module = importlib.import_module(module_path)

                # Buscar clases que sean subclases de commands.Cog
                for attribute in vars(module).values():
                    if (
                        isinstance(attribute, type)
                        and issubclass(attribute, commands.Cog)
                        and attribute is not commands.Cog
                        and attribute.__module__ == module.__name__
                    ):
                        # Instanciar y registrar el Cog
                        cog = attribute(client)
                        await client.add_cog(cog)
                        categories[key]["loaded"] += 1

            except Exception as error:
                # Registrar error de carga pero continuar con otros módulos
                categories[key]["failed"].append(
                    (file.name, type(error).__name__, error)
                )

    # Imprimir estadísticas de carga con logging
    for (cog_type, category), data in categories.items():
        label = cog_type.capitalize()

        if data["failed"]:
            # Loggear errores de carga
            for filename, error_type, exc in data["failed"]:
                logger.error(
                    f"{label} | {category} | Error loading {filename} | {error_type}: {exc}"
                )
            continue

        # Loggear éxitos de carga
        if data["loaded"] > 0:
            logger.info(
                f"{label} | {category} | successfully loaded ({data['loaded']})"
            )
