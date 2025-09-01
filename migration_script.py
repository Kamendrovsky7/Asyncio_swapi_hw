import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import declarative_base, mapped_column
from sqlalchemy import String, Integer

# строка подключения, юзер и пароль надо поменять под себя
DB_URL = "postgresql+asyncpg://celt:celt@localhost:5432/star_wars_people"

Base = declarative_base()

class Person(Base):
    __tablename__ = "people"

    id = mapped_column(Integer, primary_key=True)
    name = mapped_column(String(100))
    birth_year = mapped_column(String(20))
    eye_color = mapped_column(String(20))
    gender = mapped_column(String(20))
    hair_color = mapped_column(String(50))
    homeworld = mapped_column(String(200))
    mass = mapped_column(String(20))
    skin_color = mapped_column(String(50))

async def migration():
    eng = create_async_engine(DB_URL, echo=True)
    async with eng.begin() as con:
        await con.run_sync(Base.metadata.drop_all)
        await con.run_sync(Base.metadata.create_all) 
    await eng.dispose()

if __name__ == "__main__":
    asyncio.run(migration())
