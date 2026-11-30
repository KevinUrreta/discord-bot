# Importaciones para repositorio de configuraciones de guild
from src.infrastructure.database.connection import Database
from src.infrastructure.database.models.guild_settings import GuildSettingsModel
from src.infrastructure.database.repositories.base import BaseRepository


class GuildSettingsRepository(BaseRepository[GuildSettingsModel]):
    """Repositorio para operaciones CRUD sobre configuraciones de servidor.

    Gestiona la persistencia de preferencias personalizadas por servidor
    como prefijo de comandos, idioma, volumen y configuraciones de música.
    Hereda de BaseRepository para obtener métodos comunes de CRUD.
    """

    def __init__(self, database: Database) -> None:
        # Inicializar el repositorio con el modelo GuildSettingsModel
        super().__init__(GuildSettingsModel, database)
