from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from pytz import timezone

from sqlalchemy.orm import Session

from .database import SessionLocal
from .tasks import run_parsers_once
from .services.ranking import recalculate_ratings


scheduler = AsyncIOScheduler(timezone=timezone("Europe/Moscow"))


async def scheduled_job():
    """
    Периодическая задача: запустить парсинг и пересчёт рейтингов.
    """
    db: Session = SessionLocal()
    try:
        await run_parsers_once(db)
        recalculate_ratings(db)
    finally:
        db.close()


def start_scheduler():
    """
    Запускает планировщик с cron-триггером Every day 12:00 MSK.
    """
    if scheduler.running:
        return

    scheduler.add_job(
        scheduled_job,
        CronTrigger(hour=12, minute=0, timezone=timezone("Europe/Moscow")),
        id="daily_parsing",
        replace_existing=True,
    )
    scheduler.start()


def shutdown_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)




