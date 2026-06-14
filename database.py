

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-3433d8ecde994773b77ad51acb60e19d-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE0MTI1NTMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjNDc2LTU4MDEtNzdlNC1iZDM4LWJhMjk4ZjlkMThkNyJdfSwicnciOnsibnMiOlsiMDE5ZWM0NzYtNTgwMS03N2U0LWJkMzgtYmEyOThmOWQxOGQ3Il19fSwicmlkIjoiM2FhODY4OWUtMjllZi00NmUyLWE0NzEtMDZiNmQ2M2VjNDk2In0.H5QMvpMAhCtjItCaarxOvRG5DAIIuIubuMw06M2sryoadn3aM0f3i_FymqdC2gdzQb_vT3gW_cjcuxSyoGtMAg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

