from app.models.schemas import CheckupRead, PregnancyProfileRead

pregnancy_profiles_store: dict[str, PregnancyProfileRead] = {}
checkups_store: dict[str, CheckupRead] = {}
ingestion_events: list[dict] = []
