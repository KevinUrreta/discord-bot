# Importaciones para repositorio de miembros
from src.infrastructure.database.connection import Database
from src.infrastructure.database.models.member import MemberModel
from src.infrastructure.database.repositories.base import BaseRepository


class MemberRepository(BaseRepository[MemberModel]):
    """Repositorio para operaciones CRUD sobre miembros de servidores.

    Gestiona la persistencia de relaciones usuario-servidor,
    incluyendo apodos personalizados y fechas de unión.
    Hereda de BaseRepository para obtener métodos comunes de CRUD.
    """

    def __init__(self, database: Database) -> None:
        # Inicializar el repositorio con el modelo MemberModel
        super().__init__(MemberModel, database)
