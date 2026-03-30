from sqlalchemy import create_engine, Column, Integer, Float, String
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class IPCA(Base):
    __tablename__ = "ipca"

    id = Column(Integer, primary_key=True)
    data = Column(String, nullable=False)
    valor = Column(Float, nullable=False)


class Produto(Base):
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True)
    nome = Column(String, nullable=False)
    referencia = Column(String)
    categoria = Column(String, nullable=False)
    embalagem = Column(String)
    preco = Column(Float)
    url = Column(String)


engine = create_engine("sqlite:///cesta.db")
Session = sessionmaker(bind=engine)


def criar_banco():
    Base.metadata.create_all(engine)