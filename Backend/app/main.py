from fastapi import FastAPI
from sqlalchemy import text
from app.db.database import engine

app = FastAPI(
    title="ElectroFacil API",
    description="API REST del sistema electroFacil",
    version="0.1.0"
)

@app.get("/db-test")
def database_test():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        return {"database":result.scalar()}