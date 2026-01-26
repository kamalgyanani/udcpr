from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routers import auth, main
from app.database import engine, Base

# Create Tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="UDCPR Pro")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(main.router)
