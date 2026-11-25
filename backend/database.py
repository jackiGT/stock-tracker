import psycopg
from sqlalchemy import create_engine, URL, Table, Column, Integer, String, MetaData, text
from psycopg import OperationalError
from dotenv import load_dotenv
import os

load_dotenv()

# engine = create_engine('postgresql+psycopg://user:pass@host/name', echo=True)
url_object = URL.create(
    "postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASS"),
    host=os.getenv("DB_HOST"),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(url_object, echo=True)

meta = MetaData()

people = Table(
    "people",
    meta,
    Column('id', Integer, primary_key=True),
    Column('name', String, nullable=False),
    Column('age', Integer)
)

meta.create_all(engine)

with engine.connect() as connection:
    result = connection.execute(text("select username from users"))
    for row in result:
        print("username:", row.username)