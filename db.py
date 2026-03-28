from sqlalchemy import create_engine, Column, Integer, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from pgvector.sqlalchemy import Vector
from dotenv import load_dotenv
import os

load_dotenv()

db_port = os.getenv("DB_PORT")
db_host = os.getenv("DB_HOST")
db_name = os.getenv("DB_NAME")
db_user = os.getenv("DB_USER")
db_pass = os.getenv("DB_PASS") 

Base = declarative_base()

class Item(Base):
    __tablename__ = 'sayings'
    id = Column(Integer, primary_key=True)
    saying = Column(Text)
    embedding = Column(Vector(384))

engine = create_engine(f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}")
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def insert_saying(new_saying: Item, vector=[]):
    with Session() as session:
        session.add(new_saying)
        session.commit()

def search_saying(query_vector=[]):
    sayings = []
    with Session() as session:
        sayings = session.query(Item).order_by(
            Item.embedding.cosine_distance(query_vector)
        ).limit(5).all()

    return sayings