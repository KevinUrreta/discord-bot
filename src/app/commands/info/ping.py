# Importaciones de Discord.py para comandos y contexto
from discord.ext import commands

# Importar tipos personalizados
from src.app.client import Client
from src.helpers.embed import CustomEmbed


class Ping(commands.Cog):
    """Componente que verifica la latencia del bot con Discord.

    Permite a los usuarios consultar el tiempo de respuesta del bot
    ante los comandos dentro del servidor.
    """

    def __init__(self, client: Client) -> None:
        # Guardar referencia al cliente principal para acceder a la latencia
        self.client = client

    @commands.command(name="ping")
    async def ping(self, ctx: commands.Context) -> None:
        """Muestra la latencia en la conexión a Discord Gateway.

        Calcula la latencia del bot multiplicando el valor de gateway latency
        por 1000 para convertirlo a milisegundos.

        :param ctx: Contexto del comando de Discord que contiene información
                   sobre el canal, autor y servidor.
        """
        # Calcular latencia en milisegundos
        latency = round(self.client.latency * 1000)

        # Enviar embed de respuesta con la latencia formateada
        await ctx.send(
            embed=await CustomEmbed.create(
                ctx,
                key="app.commands.info.ping.response",  # Clave de traducción
                latency=latency,  # Latencia formateada en ms
                user=ctx.author.display_name,  # Nombre del usuario que llamó el comando
                footer_icon=ctx.author.display_avatar.url,  # URL de avatar para el pie del embed
            )
        )
