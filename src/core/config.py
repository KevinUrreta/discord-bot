from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    """Configuración de la aplicación cargada desde variables de entorno.

    Lee las credenciales y parámetros de conexión desde el archivo .env
    y variables de entorno del sistema.
    """

    # Configuración del modelo Pydantic para leer desde .env
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore", case_sensitive=False
    )
    # Token de acceso del bot de Discord (obligatorio)
    discord_token: SecretStr

    # Nombre de archivo de registro (por defecto: ./logs/discord.log)
    log_file: str = "./logs/discord.log"

    # Configuración Lavalink para reproducción de música
    lavalink_host: str
    # Contraseña del nodo Lavalink (obligatorio)
    lavalink_password: SecretStr
    # Puerto del nodo Lavalink (por defecto: configurado en .env)
    lavalink_port: str
    # Ruta al archivo Opus requerido por Lavalink (obligatorio)
    lavalink_opus: str

    # Configuración de la base de datos PostgreSQL
    # Nombre de la base de datos (obligatorio)
    postgres_db: str
    # Usuario de la base de datos (obligatorio)
    postgres_user: str
    # Contraseña de la base de datos (obligatorio)
    postgres_password: SecretStr
    # Host de la base de datos (por defecto: "postgres")
    postgres_host: str = "postgres"
    # Puerto de la base de datos (por defecto: "5432")
    postgres_port: str = "5432"

    @property
    def postgres_url(self) -> URL:
        """Construye la URL de conexión a PostgreSQL.

        Devuelve una URL con los parámetros de conexión configurados.

        :return: La URL de conexión PostgreSQL para asyncpg.
        """
        # Verificar que todas las credenciales requeridas estén presentes
        required = ["postgres_db", "postgres_user", "postgres_password"]
        if not all(getattr(self, r) for r in required):
            raise ValueError("Faltan credenciales de base de datos")

        # Construir la URL con el controlador asyncpg para PostgreSQL
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=int(self.postgres_port),
            database=self.postgres_db,
        )
