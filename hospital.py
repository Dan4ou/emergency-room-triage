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
