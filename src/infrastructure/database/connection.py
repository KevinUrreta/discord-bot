# Importaciones para gestión de sesiones y tipado avanzado
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from functools import wraps
from typing import Any, ParamSpec, TypeVar

# Importaciones de SQLAlchemy para conexión asíncrona
from sqlalchemy import URL
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

# TypeVars para decorador genérico
F = TypeVar("F", bound=Callable[..., Awaitable[Any]])
P = ParamSpec("P")
R = TypeVar("R")


def with_session(func: Callable[..., Awaitable[R]]) -> Callable[..., Awaitable[R]]:
    """Decorador que gestiona sesiones de base de datos automáticamente.

    Proporciona una sesión de AsyncSession al método decorado y
    maneja commit/rollback automáticamente.

    :param func: Función a decorar que requiere sesión de base de datos.
    :return: Función decorada con gestión de sesión.
    """

    @wraps(func)
    async def wrapper(self: Any, *args: Any, **kwargs: Any) -> R:
        # Obtener sesión del pool y ejecutar la función
        async with self._db.get_session() as session:
            return await func(self, *args, **kwargs, session=session)

    return wrapper


class Base(DeclarativeBase):
    """Clase base declarativa para todos los modelos ORM de la base de datos.

    Todos los modelos persistentes deben heredar de esta clase para
    que SQLAlchemy pueda mapear las relaciones entre clases y tablas.
    """


class Database:
    """Gestor de conexión a la base de datos PostgreSQL asíncrona.

    Proporciona métodos para crear tablas, gestionar sesiones y cerrar conexiones.

    :param url: URL de conexión a la base de datos.
    """

    def __init__(self, url: str | URL) -> None:
        """Inicializa la conexión a la base de datos.

        Crea el motor de conexión y el factory de sesiones.

        :param url: URL de conexión a la base de datos.
        """
        # pool_pre_ping=True verifica la conexión antes de usarla
        # Esto ayuda a detectar conexiones caídas
        self.engine = create_async_engine(url, pool_pre_ping=True)
        # expire_on_commit=False mantiene los objetos válidos después del commit
        self.session_maker = async_sessionmaker(self.engine, expire_on_commit=False)

    @asynccontextmanager
    async def get_session(self) -> AsyncIterator[AsyncSession]:
        """Proporciona una sesión de base de datos con manejo automático de transacciones.

        El context manager gestiona automáticamente:
        - Commit en caso de éxito
        - Rollback en caso de excepción
        - Cierre de sesión al finalizar

        :return: Context manager con sesión async.
        """
        async with self.session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    async def create_tables(self):
        """Crea las tablas necesarias en la base de datos.

        Usa metadata de SQLAlchemy para crear todas las tablas definidas
        en los modelos ORM. Si las tablas ya existen, no hace nada.
        """
        async with self.engine.begin() as connection:
            await connection.run_sync(
                lambda sync_conn: Base.metadata.create_all(bind=sync_conn)
            )

    async def close(self) -> None:
        """Cierra la conexión a la base de datos.

        Libera recursos del engine de SQLAlchemy y cierra el pool de conexiones.
        Llamar a este método al detener el bot.
        """
        await self.engine.dispose()
