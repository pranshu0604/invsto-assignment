from prisma import Prisma
from typing import AsyncGenerator

# Global Prisma client instance
prisma_client = Prisma()

async def get_db() -> AsyncGenerator[Prisma, None]:
    """
    Dependency to get database session
    """
    if not prisma_client.is_connected():
        await prisma_client.connect()
    try:
        yield prisma_client
    finally:
        pass  # Keep connection open for performance

async def init_db():
    """
    Initialize database connection
    """
    if not prisma_client.is_connected():
        await prisma_client.connect()

async def close_db():
    """
    Close database connection
    """
    if prisma_client.is_connected():
        await prisma_client.disconnect()
