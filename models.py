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
