import asyncio

from database import async_engine
from models import Base


async def create_tables():
    async with async_engine.begin() as engine:
        await engine.run_sync(Base.metadata.create_all)


if __name__ == "__main__":
    asyncio.run(create_tables())