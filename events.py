import random

RANDOM_EVENTS = [
    ("Верижна катастрофа на магистралата! Пристигат 2 спешни случая.", "surge"),
    ("Дарение на медикаменти! Всички пациенти получават +15% живот.", "donation"),
    ("Токов удар в отделението! Всички нестабилизирани пациенти губят 10% живот.", "blackout"),
]

def trigger_random_event(hospital):
    if random.random() > 0.35:
        return None

    desc, event_type = random.choice(RANDOM_EVENTS)
    if event_type == "surge":
        hospital.admit_patient()
        hospital.admit_patient()
    elif event_type == "donation":
        for p in hospital.patients:
            p.health = min(p.max_health, p.health + 15)
    elif event_type == "blackout":
        for p in hospital.patients:
            if not p.stabilized:
                p.health -= 10
    return desc
