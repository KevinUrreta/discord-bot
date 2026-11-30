# Importaciones estándar de Python para fechas y tipado
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Optional

# Importaciones de SQLAlchemy para definición de modelos ORM
from sqlalchemy import BigInteger, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Importar la clase base para todos los modelos
from src.infrastructure.database.connection import Base

# Importaciones condicionales para evitar importaciones circulares
if TYPE_CHECKING:
    from src.infrastructure.database.models.guild_settings import GuildSettingsModel
    from src.infrastructure.database.models.member import MemberModel


class GuildModel(Base):
    """Modelo ORM para la tabla de servidores de Discord.

    Representa la información básica de cada servidor conectado al bot.
    """

    # Nombre de la tabla en la base de datos
    __tablename__ = "guilds"

    # ID de Discord del servidor (BigInteger para IDs grandes)
    # primary_key=True: es la clave primaria de la tabla
    # autoincrement=False: el ID viene de Discord, no es autoincremental
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)

    # Nombre del servidor (máximo 100 caracteres, obligatorio)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    # Marca de tiempo de cuando el bot se unió al servidor
    # Default: fecha y hora actuales en UTC
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    # Relación one-to-one con GuildSettingsModel
    # back_populates: define la relación bidireccional
    # cascade: elimina ajustes cuando se borra el servidor
    # uselist=False: indica que es una relación one-to-one, no one-to-many
    settings: Mapped[Optional["GuildSettingsModel"]] = relationship(
        back_populates="guild", cascade="all, delete-orphan", uselist=False
    )

    # Relación one-to-many con MemberModel
    # back_populates: define la relación bidireccional
    # cascade: elimina miembros cuando se borra el servidor
    members: Mapped[list["MemberModel"]] = relationship(
        back_populates="guild", cascade="all, delete-orphan"
    )
