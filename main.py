import uvicorn
from fastapi import FastAPI

from src.routes.dashboard import router as dashboard_router
from src.routes.health import router as health_router


app = FastAPI(
    title="Investor Intelligence API",
    version="1.0.0"
)


app.include_router(
    health_router,
    tags=['Health']
)

app.include_router(
    dashboard_router,
    prefix="/api",
    tags=["Dashboard"]
)

if __name__ == "__main__":
   
    uvicorn.run(app, host="0.0.0.0", port=8080)