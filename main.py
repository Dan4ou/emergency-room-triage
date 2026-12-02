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
