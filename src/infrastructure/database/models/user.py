# Importaciones estándar de Python para fechas y tipado
from datetime import UTC, datetime
from typing import TYPE_CHECKING

# Importaciones de SQLAlchemy para definición de modelos ORM
from sqlalchemy import BigInteger, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Importar la clase base para todos los modelos
from src.infrastructure.database.connection import Base

# Importaciones condicionales para evitar importaciones circulares
if TYPE_CHECKING:
    from src.infrastructure.database.models.member import MemberModel


class UserModel(Base):
    """Modelo ORM para la tabla de usuarios de Discord.

    Representa la información básica de cada usuario que interactúa con el bot.
    """

    # Nombre de la tabla en la base de datos
    __tablename__ = "users"

    # ID de Discord del usuario (BigInteger para IDs grandes)
    # primary_key=True: es la clave primaria de la tabla
    # autoincrement=False: el ID viene de Discord, no es autoincremental
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)

    # Nombre de usuario de Discord (máximo 100 caracteres, obligatorio)
    username: Mapped[str] = mapped_column(String(100), nullable=False)

    # Marca de tiempo de creación del registro (con zona horaria)
    # Default: fecha y hora actuales en UTC
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    # Relación one-to-many con MemberModel
    # back_populates: define la relación bidireccional
    # cascade: elimina miembros cuando se elimina un usuario
    memberships: Mapped[list["MemberModel"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
