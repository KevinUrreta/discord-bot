# Configuración del sistema de logging del bot
# Proporciona logging a consola y archivo con formato estandarizado
import logging
from pathlib import Path

from src.core.config import Settings

# Cargar configuración para obtener ruta del archivo de log
# El noinspection suprime advertencias del IDE sobre el uso de argumentos
# no explícitos en la inicialización de Settings
settings = Settings()

# Formato del log: [timestamp] [nivel] nombre: mensaje
formatter = logging.Formatter(
    fmt="[%(asctime)s] [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# Crear directorio del archivo de log si no existe
path = Path(settings.log_file)
path.parent.mkdir(parents=True, exist_ok=True)

# Handler para salida en consola (CLI)
cli = logging.StreamHandler()
cli.setFormatter(formatter)

# Handler para archivo de log con codificación UTF-8
file = logging.FileHandler(path, encoding="utf-8")
file.setLevel(logging.INFO)
file.setFormatter(formatter)

# Configurar logger raíz con nivel INFO
root = logging.getLogger()
root.setLevel(logging.INFO)

# Agregar handlers si no existen (previene duplicados)
if not root.handlers:
    root.addHandler(cli)
    root.addHandler(file)

# Configuración específica para biblioteca discord.py
discord = logging.getLogger("discord")
discord.setLevel(logging.INFO)
discord.propagate = True

# Logger raíz del proyecto para uso general
logger = logging.getLogger()
