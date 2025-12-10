from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .routers import suppliers, offers, analytics
from .tasks import run_parsers_once
from .services.ranking import recalculate_ratings
from .scheduler import start_scheduler, shutdown_scheduler

app = FastAPI(title="Beton Market Aggregator API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    # Для MVP создаём таблицы автоматически. В будущем заменить на миграции.
    Base.metadata.create_all(bind=engine)
    start_scheduler()


@app.on_event("shutdown")
def on_shutdown():
    shutdown_scheduler()


app.include_router(suppliers.router)
app.include_router(offers.router)
app.include_router(analytics.router)


@app.post("/api/v1/admin/parsing/run")
async def run_parsing_now(db: Session = Depends(get_db)):
    """
    Ручной запуск демо-парсинга.
    В дальнейшем будет защищён авторизацией и расширен под несколько источников.
    """
    await run_parsers_once(db)
    recalculate_ratings(db)
    return {"status": "ok"}



@app.get("/api/v1/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/v1/info")
async def info():
    return {
        "name": "Beton Market Aggregator",
        "version": "0.1.0",
        "description": "API для агрегатора рынка бетона в Санкт-Петербурге",
    }


