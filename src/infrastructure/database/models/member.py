# Importaciones estándar de Python para fechas y tipado
from datetime import UTC, datetime
from typing import TYPE_CHECKING

# Importaciones de SQLAlchemy para definición de modelos ORM
from sqlalchemy import BigInteger, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Importar la clase base para todos los modelos
from src.infrastructure.database.connection import Base

# Importaciones condicionales para evitar importaciones circulares
if TYPE_CHECKING:
    from src.infrastructure.database.models.guild import GuildModel
    from src.infrastructure.database.models.user import UserModel


class MemberModel(Base):
    """Modelo ORM para la tabla de miembros en servidores.

    Representa la relación entre usuarios y servidores con información
    adicional como apodo y fecha de unión al servidor.
    """

    # Nombre de la tabla en la base de datos
    __tablename__ = "members"

    # ID del servidor (clave primaria compuesta)
    # ForeignKey con ondelete="CASCADE": elimina miembros cuando se borra el servidor
    guild_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("guilds.id", ondelete="CASCADE"), primary_key=True
    )

    # ID del usuario (clave primaria compuesta)
    # ForeignKey con ondelete="CASCADE": elimina miembros cuando se borra el usuario
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )

    # Apodo personalizado en el servidor (opcional, máximo 100 caracteres)
    # Puede ser None si el usuario no tiene apodo en ese servidor
    nickname: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Marca de tiempo de cuando el usuario se unió al servidor
    # Default: fecha y hora actuales en UTC
    joined_guild_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    # Relación con GuildModel (many-to-one)
    guild: Mapped["GuildModel"] = relationship(back_populates="members")

    # Relación con UserModel (many-to-one)
    user: Mapped["UserModel"] = relationship(back_populates="memberships")
