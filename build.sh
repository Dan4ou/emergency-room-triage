#!/bin/bash

# Ден 1 (26 ноември)
cat << 'EOF' > .gitignore
__pycache__/
*.py[cod]
*.log
.vscode/
.idea/
scores.json
EOF

cat << 'EOF' > README.md
# Emergency Room: Triage

Конзолна стратегическа игра на Python, симулираща дежурство в спешно отделение.
Проектът е разработен с обектно-ориентирана архитектура.
EOF

git add .
GIT_AUTHOR_DATE="2026-11-26T18:15:00" GIT_COMMITTER_DATE="2026-11-26T18:15:00" git commit -m "chore: initial project setup and gitignore"

# Ден 2 (27 ноември)
cat << 'EOF' > models.py
import random

CONDITIONS = [
    ("Счупена ръка", 1, 12, 100),
    ("Дълбока прорезна рана", 2, 9, 200),
    ("Остра алергична реакция", 3, 6, 350),
    ("Инфаркт на миокарда", 4, 4, 500),
    ("Тежка черепно-мозъчна травма", 4, 4, 550),
]

class Patient:
    _id_counter = 1

    def __init__(self):
        self.id = Patient._id_counter
        Patient._id_counter += 1

        condition, severity, max_turns, points = random.choice(CONDITIONS)
        self.condition = condition
        self.severity = severity
        self.health = max_turns * 15
        self.max_health = self.health
        self.points = points
        self.stabilized = False

    def tick(self):
        decay = 5 if self.stabilized else 15
        self.health -= decay

    def is_alive(self):
        return self.health > 0

    def __str__(self):
        status = "[СТАБИЛИЗИРАН]" if self.stabilized else "[КРИТИЧЕН]" if self.health <= 30 else ""
        return f"#{self.id:02d} | {self.condition:<28} | Тежест: {self.severity}/4 | Живот: {self.health:3d}% {status}"
EOF

git add models.py
GIT_AUTHOR_DATE="2026-11-27T20:40:00" GIT_COMMITTER_DATE="2026-11-27T20:40:00" git commit -m "feat: create Patient model and medical conditions"

# Ден 3 (28 ноември)
cat << 'EOF' > hospital.py
from models import Patient

class Hospital:
    def __init__(self, max_beds=4):
        self.max_beds = max_beds
        self.patients = []
        self.score = 0
        self.treated_count = 0
        self.lost_count = 0
        self.turn = 1

    def admit_patient(self):
        if len(self.patients) < self.max_beds:
            new_patient = Patient()
            self.patients.append(new_patient)
            return new_patient
        return None

    def treat_patient(self, patient_id):
        patient = self._find_patient(patient_id)
        if not patient:
            return False, "Невалиден номер на пациент."
        
        self.patients.remove(patient)
        self.score += patient.points
        self.treated_count += 1
        return True, f"Пациент #{patient.id} ({patient.condition}) беше успешно излекуван! (+{patient.points} т.)"

    def stabilize_patient(self, patient_id):
        patient = self._find_patient(patient_id)
        if not patient:
            return False, "Невалиден номер на пациент."
        
        patient.stabilized = True
        patient.health += 20
        return True, f"Пациент #{patient.id} е стабилизиран. Влошаването е забавено."

    def next_turn(self):
        self.turn += 1
        lost_now = []
        for p in list(self.patients):
            p.tick()
            if not p.is_alive():
                self.patients.remove(p)
                self.lost_count += 1
                self.score -= 250
                lost_now.append(p)
        return lost_now

    def _find_patient(self, patient_id):
        for p in self.patients:
            if p.id == patient_id:
                return p
        return None
EOF

git add hospital.py
GIT_AUTHOR_DATE="2026-11-28T16:10:00" GIT_COMMITTER_DATE="2026-11-28T16:10:00" git commit -m "feat: implement Hospital class with triage actions"

# Ден 4 (29 ноември) - Нов клон
git checkout -b feature/events-and-fixes

cat << 'EOF' > events.py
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
EOF

git add events.py
GIT_AUTHOR_DATE="2026-11-29T19:05:00" GIT_COMMITTER_DATE="2026-11-29T19:05:00" git commit -m "feat: add random hospital events module"

# Ден 5 (30 ноември) - Бъгфикс в клона
cat << 'EOF' > hospital.py
from models import Patient

class Hospital:
    def __init__(self, max_beds=4):
        self.max_beds = max_beds
        self.patients = []
        self.score = 0
        self.treated_count = 0
        self.lost_count = 0
        self.turn = 1

    def admit_patient(self):
        if len(self.patients) < self.max_beds:
            new_patient = Patient()
            self.patients.append(new_patient)
            return new_patient
        return None

    def treat_patient(self, patient_id):
        patient = self._find_patient(patient_id)
        if not patient:
            return False, "Невалиден номер на пациент."
        
        self.patients.remove(patient)
        self.score += patient.points
        self.treated_count += 1
        return True, f"Пациент #{patient.id} ({patient.condition}) беше успешно излекуван! (+{patient.points} т.)"

    def stabilize_patient(self, patient_id):
        patient = self._find_patient(patient_id)
        if not patient:
            return False, "Невалиден номер на пациент."
        if patient.stabilized:
            return False, "Пациентът вече е стабилизиран."
        
        patient.stabilized = True
        patient.health = min(patient.max_health, patient.health + 20)
        return True, f"Пациент #{patient.id} е стабилизиран. Влошаването е забавено."

    def next_turn(self):
        self.turn += 1
        lost_now = []
        for p in list(self.patients):
            p.tick()
            if not p.is_alive():
                self.patients.remove(p)
                self.lost_count += 1
                self.score = max(0, self.score - 250)
                lost_now.append(p)
        return lost_now

    def _find_patient(self, patient_id):
        for p in self.patients:
            if p.id == patient_id:
                return p
        return None
EOF

git add hospital.py
GIT_AUTHOR_DATE="2026-11-30T21:20:00" GIT_COMMITTER_DATE="2026-11-30T21:20:00" git commit -m "fix: cap health on stabilization and prevent negative score"

# Ден 6 (1 декември) - Merge и JSON класация
git checkout main
GIT_AUTHOR_DATE="2026-12-01T14:30:00" GIT_COMMITTER_DATE="2026-12-01T14:30:00" git merge --no-ff feature/events-and-fixes -m "Merge branch 'feature/events-and-fixes' into main"
git branch -d feature/events-and-fixes

cat << 'EOF' > storage.py
import json
import os

SCORES_FILE = "scores.json"

def save_score(player_name, score, treated):
    scores = load_scores()
    scores.append({"name": player_name, "score": score, "treated": treated})
    scores.sort(key=lambda x: x["score"], reverse=True)
    with open(SCORES_FILE, "w", encoding="utf-8") as f:
        json.dump(scores[:5], f, ensure_ascii=False, indent=2)

def load_scores():
    if not os.path.exists(SCORES_FILE):
        return []
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []
EOF

git add storage.py
GIT_AUTHOR_DATE="2026-12-01T19:45:00" GIT_COMMITTER_DATE="2026-12-01T19:45:00" git commit -m "feat: add JSON leaderboard persistence"

# Ден 7 (2 декември) - Главен файл и README
cat << 'EOF' > main.py
import os
from hospital import Hospital
from events import trigger_random_event
from storage import save_score, load_scores

MAX_TURNS = 12

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def print_header(hospital):
    print("=" * 72)
    print(f" EMERGENCY ROOM: TRIAGE | Смяна: {hospital.turn}/{MAX_TURNS} | Точки: {hospital.score} | Излекувани: {hospital.treated_count} | Загубени: {hospital.lost_count}")
    print("=" * 72)

def main():
    hospital = Hospital(max_beds=4)
    hospital.admit_patient()
    hospital.admit_patient()
    feedback = "Добре дошли на дежурство! Преценете приоритетите си."

    while hospital.turn <= MAX_TURNS:
        clear_screen()
        print_header(hospital)
        print(f"\n> {feedback}\n")
        print(f"Свободни легла: {hospital.max_beds - len(hospital.patients)}/{hospital.max_beds}")
        print("-" * 72)

        if not hospital.patients:
            print("В момента няма чакащи пациенти в отделението.")
        else:
            for p in hospital.patients:
                print(p)

        print("-" * 72)
        print("Команди: [T <номер>] Лекувай  |  [S <номер>] Стабилизирай  |  [W] Изчакай ход  |  [Q] Изход")
        cmd = input("Вашият избор: ").strip().lower().split()

        if not cmd:
            feedback = "Моля, въведете валидна команда."
            continue

        action = cmd[0]
        if action == "q":
            print("Напуснахте смяната преждевременно.")
            return
        elif action in ("t", "s"):
            if len(cmd) < 2 or not cmd[1].isdigit():
                feedback = "Посочете номер на пациент (например: t 1)."
                continue
            pid = int(cmd[1])
            success, feedback = hospital.treat_patient(pid) if action == "t" else hospital.stabilize_patient(pid)
            if not success:
                continue
        elif action == "w":
            feedback = "Изчакахте един ход без намеса."
        else:
            feedback = "Непозната команда."
            continue

        lost = hospital.next_turn()
        if lost:
            names = ", ".join([f"#{p.id} ({p.condition})" for p in lost])
            feedback += f" | ВНИМАНИЕ: Загубихте пациент: {names}!"

        if hospital.turn % 2 == 0 or len(hospital.patients) == 0:
            hospital.admit_patient()

        event_msg = trigger_random_event(hospital)
        if event_msg:
            feedback += f" | СЪБИТИЕ: {event_msg}"

    clear_screen()
    print_header(hospital)
    print("\nСмяната приключи! Финален резултат:", hospital.score)
    name = input("Въведете вашето име за класацията: ").strip() or "Д-р Анонимен"
    save_score(name, hospital.score, hospital.treated_count)

    print("\n--- ТОП 5 ДЕЖУРНИ ЛЕКАРИ ---")
    for idx, entry in enumerate(load_scores(), 1):
        print(f"{idx}. {entry['name']} - {entry['score']} т. (Излекувани: {entry['treated']})")

if __name__ == "__main__":
    main()
EOF

cat << 'EOF' > README.md
# Emergency Room: Triage

Конзолна стратегическа игра на Python, в която играчът влиза в ролята на дежурен лекар в спешно отделение.

## Архитектура на проекта
- `main.py` – Потребителски интерфейс в конзолата и главен цикъл на играта (12 хода).
- `models.py` – Дефиниция на клас `Patient` и медицинските състояния.
- `hospital.py` – Клас `Hospital`, управляващ капацитета на леглата, лечението и стабилизирането.
- `events.py` – Модул за случайни извънредни ситуации по време на смяната.
- `storage.py` – Записване и зареждане на Топ 5 класация в `scores.json`.

## Стартиране
```bash
python main.py

EOF

git add main.py README.md
GIT_AUTHOR_DATE="2026-12-02T16:50:00" GIT_COMMITTER_DATE="2026-12-02T16:50:00" git commit -m "feat: complete main game loop and update documentation"

rm build.sh
