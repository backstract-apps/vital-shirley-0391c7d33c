

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-c23c28d8d0eb4d83b3786207ad00a389-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzcyNjI2OTAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWRjZDFjLTYwMDEtNzkxMi1iNGFmLTg4ZDkzOTdkN2ZkNCJdfSwicnciOnsibnMiOlsiMDE5ZGNkMWMtNjAwMS03OTEyLWI0YWYtODhkOTM5N2Q3ZmQ0Il19fSwicmlkIjoiMmUwNzVjZWUtY2RjNy00MGFjLWFhYWYtNWFiMjBkZTUwODk0In0.XaTn4fjOATwH2va4GOHTX6VsHe1C6PjasfI6cx1LZt0WsXwwtSX5E_AADuvRgEYNTiJ7uUJltJc982c8WTadDQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

