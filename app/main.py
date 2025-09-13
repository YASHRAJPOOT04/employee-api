import uvicorn
from fastapi import FastAPI

from .db import init_db
from .routers import employees as employees_router
from .auth import router as auth_router

app = FastAPI(title="Employee Assessment API")


@app.on_event("startup")
async def on_startup() -> None:
	await init_db()


app.include_router(auth_router, prefix="", tags=["auth"])
app.include_router(employees_router.router, prefix="", tags=["employees"])


if __name__ == "__main__":
	uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
