# Importaciones para logging y manejo de audio con Lavalink
import logging

import wavelink

# Logger específico para mensajes del módulo
logger = logging.getLogger("discord")


class Lavalink:
    """Gestiona la conexión con el nodo Lavalink para reproducción de música.

    Proporciona métodos para conectar el bot con el servidor Lavalink.
    Lavalink es un servidor de audio independiente escrito en Kotlin que
    maneja la reproducción de música de forma aislada del proceso del bot.
    """

    @staticmethod
    async def connect_lavalink(client) -> None:
        """Conecta el bot al servidor Lavalink.

        Establece la conexión con el pool de nodos Lavalink usando la configuración.
        Esta función es llamada durante el setup_hook del bot.

        :param client: Instancia del cliente principal del bot.
        """
        # Verificar si ya existe una conexión activa
        if wavelink.Pool.nodes:
            return

        # Obtener configuración desde el cliente
        settings = client.settings

        try:
            # noinspection HttpUrlsUsage
            # Conectar al pool de nodos Lavalink
            # No se usa HTTPS porque Lavalink escucha en HTTP por defecto
            await wavelink.Pool.connect(
                nodes=[
                    wavelink.Node(
                        identifier="main",  # Nombre del nodo para referencia
                        uri=f"http://{settings.lavalink_host}:{settings.lavalink_port}",
                        password=settings.lavalink_password.get_secret_value(),
                    )
                ],
                client=client,  # Cliente Discord que recibirá eventos de audio
            )
            logger.info("Lavalink node connected successfully.")
        except Exception:
            # Loggear el error con traceback completo y re-levantar
            logger.exception("Error connecting to Lavalink.")
            raise
