from fastapi import FastAPI
from app.routers import users
from app.database import create_db_and_tables

app = FastAPI(
    title="User CRUD API",
    description="CRUD API untuk Users Module dengan Validasi Data",
    version="1.0.0"
)

# @app.on_event("startup")
def on_startup():
    create_db_and_tables()

# Include routers
app.include_router(users.router)

@app.get("/")
def read_root():
    return {"message": "User CRUD API is running!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)