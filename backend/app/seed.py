"""Run with: python -m app.seed  (from backend/, venv active)"""
import datetime

from .database import Base, SessionLocal, engine
from . import models

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if db.query(models.Company).count() == 0:
    companies = {
        "Anthropic": "https://anthropic.com",
        "Google": "https://google.com",
        "OpenAI": "https://openai.com",
        "Meta": "https://meta.com",
        "Jane Street": "https://janestreet.com",
        "JPMorgan Chase": "https://jpmorganchase.com",
        "Notion": "https://notion.so",
    }
    objs = {}
    for name, site in companies.items():
        c = models.Company(name=name, website=site)
        db.add(c)
        objs[name] = c
    db.commit()

    today = datetime.date.today()
    seed_apps = [
        ("Anthropic", "ML Platform Engineer", "ONSITE", 40, 2),
        ("Google", "Software Engineer, AI/ML", "APPLIED", 55, 55),
        ("OpenAI", "Applied AI Engineer", "PHONE_SCREEN", 30, 10),
        ("Meta", "Staff Software Engineer", "REJECTED", 70, 60),
        ("Jane Street", "Software Engineer", "APPLIED", 20, 20),
        ("JPMorgan Chase", "Senior AI/ML Engineer", "ONSITE", 25, 5),
        ("Notion", "AI Engineer", "GHOSTED", 90, 80),
    ]
    for company_name, role, status, days_since_applied, days_since_update in seed_apps:
        app_obj = models.Application(
            company_id=objs[company_name].id,
            role=role,
            status=status,
            applied_date=today - datetime.timedelta(days=days_since_applied),
            last_update_date=today - datetime.timedelta(days=days_since_update),
        )
        db.add(app_obj)
    db.commit()
    print("Seeded.")
else:
    print("Already seeded, skipping.")

db.close()
