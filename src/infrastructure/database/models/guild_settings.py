# Importaciones para tipado condicional
from typing import TYPE_CHECKING

# Importaciones de SQLAlchemy para definición de modelos ORM
from sqlalchemy import BigInteger, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Importar la clase base para todos los modelos
from src.infrastructure.database.connection import Base

# Importaciones condicionales para evitar importaciones circulares
if TYPE_CHECKING:
    from src.infrastructure.database.models.guild import GuildModel


class GuildSettingsModel(Base):
    """Modelo ORM para la tabla de configuraciones por servidor.

    Almacena preferencias personalizadas de cada servidor como prefijo,
    idioma, volumen y modo de reproducción automática.
    """

    # Nombre de la tabla en la base de datos
    __tablename__ = "guild_settings"

    # ID del servidor (clave primaria compuesta)
    # ForeignKey con ondelete="CASCADE": elimina ajustes cuando se borra el servidor
    guild_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("guilds.id", ondelete="CASCADE"), primary_key=True
    )

    # Prefijo de comandos del bot (máximo 10 caracteres, por defecto "!")
    prefix: Mapped[str] = mapped_column(String(10), default="!", nullable=False)

    # Código de idioma para traducciones (máximo 10 caracteres, por defecto "en")
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)

    # Volumen de reproducción de música (0-100, por defecto 100)
    volume: Mapped[int] = mapped_column(default=100, nullable=False)

    # Estado de reproducción automática (máximo 20 caracteres, por defecto "disabled")
    # Opciones comunes: "enabled", "disabled"
    autoplay: Mapped[str] = mapped_column(
        String(20), default="disabled", nullable=False
    )

    # Relación one-to-one con GuildModel
    # back_populates: define la relación bidireccional
    guild: Mapped["GuildModel"] = relationship(back_populates="settings")
