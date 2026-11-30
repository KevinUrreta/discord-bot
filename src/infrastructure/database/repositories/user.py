# Importaciones para repositorio de usuarios
from src.infrastructure.database.connection import Database
from src.infrastructure.database.models.user import UserModel
from src.infrastructure.database.repositories.base import BaseRepository


class UserRepository(BaseRepository[UserModel]):
    """Repositorio para operaciones CRUD sobre usuarios.

    Gestiona la persistencia de información de usuarios en la base de datos.
    Hereda de BaseRepository para obtener métodos comunes de CRUD.
    Los usuarios se registran cuando interactúan con el bot.
    """

    def __init__(self, database: Database) -> None:
        # Inicializar el repositorio con el modelo UserModel
        super().__init__(UserModel, database)
