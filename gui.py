import tkinter as tk
from tkinter import messagebox, simpledialog
from hospital import Hospital
from events import trigger_random_event
from storage import save_score, load_scores

MAX_TURNS = 12

class TriageApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Emergency Room: Triage")
        self.root.geometry("760x580")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(False, False)

        self.hospital = Hospital(max_beds=4)
        self.hospital.admit_patient()
        self.hospital.admit_patient()

        self.setup_ui()
        self.refresh_ui("Добре дошли на дежурство! Кликнете върху действие за пациент.")

    def setup_ui(self):
        # Горен панел (Статистика)
        header = tk.Frame(self.root, bg="#181825", pady=12, padx=20)
        header.pack(fill="x")

        self.lbl_title = tk.Label(
            header, text="🏥 EMERGENCY ROOM: TRIAGE", font=("Segoe UI", 14, "bold"),
            fg="#cdd6f4", bg="#181825"
        )
        self.lbl_title.pack(side="left")

        self.lbl_stats = tk.Label(
            header, text="", font=("Segoe UI", 11, "bold"),
            fg="#a6e3a1", bg="#181825"
        )
        self.lbl_stats.pack(side="right")

        # Лента за известия / събития
        self.lbl_status = tk.Label(
            self.root, text="", font=("Segoe UI", 10, "italic"),
            fg="#f9e2af", bg="#313244", pady=8, padx=15, wraplength=720
        )
        self.lbl_status.pack(fill="x", padx=20, pady=(15, 10))

        # Контейнер за 4-те болнични легла
        self.beds_frame = tk.Frame(self.root, bg="#1e1e2e")
        self.beds_frame.pack(fill="both", expand=True, padx=20, pady=5)

        self.bed_widgets = []
        for i in range(4):
            card = tk.Frame(self.beds_frame, bg="#282839", bd=1, relief="ridge", padx=15, pady=10)
            card.pack(fill="x", pady=6)

            top_row = tk.Frame(card, bg="#282839")
            top_row.pack(fill="x")

            lbl_info = tk.Label(top_row, text="", font=("Segoe UI", 11, "bold"), fg="#cdd6f4", bg="#282839")
            lbl_info.pack(side="left")

            lbl_badge = tk.Label(top_row, text="", font=("Segoe UI", 9, "bold"), bg="#282839")
            lbl_badge.pack(side="right")

            # Прогрес бар за живота
            bar_bg = tk.Canvas(card, height=14, bg="#181825", highlightthickness=0)
            bar_bg.pack(fill="x", pady=(8, 8))

            btn_row = tk.Frame(card, bg="#282839")
            btn_row.pack(fill="x")

            btn_treat = tk.Button(
                btn_row, text="💉 Излекувай", font=("Segoe UI", 9, "bold"),
                bg="#a6e3a1", fg="#11111b", activebackground="#94e2d5",
                relief="flat", padx=12, pady=3, cursor="hand2"
            )
            btn_treat.pack(side="left", padx=(0, 8))

            btn_stab = tk.Button(
                btn_row, text="🩺 Стабилизирай", font=("Segoe UI", 9, "bold"),
                bg="#89b4fa", fg="#11111b", activebackground="#74c7ec",
                relief="flat", padx=12, pady=3, cursor="hand2"
            )
            btn_stab.pack(side="left")

            self.bed_widgets.append({
                "card": card, "info": lbl_info, "badge": lbl_badge,
                "bar": bar_bg, "treat": btn_treat, "stab": btn_stab
            })

        # Долен панел с контролни бутони
        footer = tk.Frame(self.root, bg="#1e1e2e", pady=12, padx=20)
        footer.pack(fill="x")

        btn_wait = tk.Button(
            footer, text="⏭ Изчакай ход (Без намеса)", font=("Segoe UI", 10, "bold"),
            bg="#fab387", fg="#11111b", relief="flat", padx=15, pady=6, cursor="hand2",
            command=self.wait_turn
        )
        btn_wait.pack(side="left")

        btn_scores = tk.Button(
            footer, text="🏆 Класация", font=("Segoe UI", 10, "bold"),
            bg="#cba6f7", fg="#11111b", relief="flat", padx=15, pady=6, cursor="hand2",
            command=self.show_leaderboard
        )
        btn_scores.pack(side="right")

    def refresh_ui(self, message):
        h = self.hospital
        self.lbl_stats.config(
            text=f"Смяна: {h.turn}/{MAX_TURNS}   |   Точки: {h.score}   |   Спасени: {h.treated_count}   |   Загубени: {h.lost_count}"
        )
        self.lbl_status.config(text=message)

        for idx, w in enumerate(self.bed_widgets):
            if idx < len(h.patients):
                p = h.patients[idx]
                w["info"].config(text=f"Легло #{idx+1}  •  Пациент #{p.id:02d}: {p.condition} (Тежест {p.severity}/4)")

                if p.stabilized:
                    w["badge"].config(text="СТАБИЛИЗИРАН", fg="#89b4fa")
                elif p.health <= 30:
                    w["badge"].config(text="КРИТИЧНО СЪСТОЯНИЕ!", fg="#f38ba8")
                else:
                    w["badge"].config(text="АКТИВЕН", fg="#a6e3a1")

                # Рисуване на прогрес бара
                w["bar"].delete("all")
                pct = max(0, min(1.0, p.health / p.max_health))
                color = "#a6e3a1" if pct > 0.5 else "#f9e2af" if pct > 0.25 else "#f38ba8"
                w["bar"].create_rectangle(0, 0, int(680 * pct), 14, fill=color, outline="")
                w["bar"].create_text(340, 7, text=f"Живот: {p.health}%", fill="#11111b" if pct > 0.45 else "#cdd6f4", font=("Segoe UI", 8, "bold"))

                w["treat"].config(state="normal", command=lambda pid=p.id: self.handle_action("treat", pid))
                w["stab"].config(state="disabled" if p.stabilized else "normal", command=lambda pid=p.id: self.handle_action("stab", pid))
            else:
                w["info"].config(text=f"Легло #{idx+1}  •  Свободно легло")
                w["badge"].config(text="ПРАЗНО", fg="#6c7086")
                w["bar"].delete("all")
                w["treat"].config(state="disabled")
                w["stab"].config(state="disabled")

    def handle_action(self, action, pid):
        if action == "treat":
            success, msg = self.hospital.treat_patient(pid)
        else:
            success, msg = self.hospital.stabilize_patient(pid)

        if success:
            self.advance_turn(msg)

    def wait_turn(self):
        self.advance_turn("Изчакахте един ход без намеса.")

    def advance_turn(self, feedback):
        lost = self.hospital.next_turn()
        if lost:
            names = ", ".join([f"#{p.id} ({p.condition})" for p in lost])
            feedback += f"  |  ⚠️ Загубихте пациент: {names}!"

        if self.hospital.turn % 2 == 0 or len(self.hospital.patients) == 0:
            self.hospital.admit_patient()

        event_msg = trigger_random_event(self.hospital)
        if event_msg:
            feedback += f"  |  🚨 СЪБИТИЕ: {event_msg}"

        if self.hospital.turn > MAX_TURNS:
            self.refresh_ui("Смяната приключи!")
            self.end_game()
        else:
            self.refresh_ui(feedback)

    def end_game(self):
        name = simpledialog.askstring(
            "Край на смяната",
            f"Смяната приключи!\nФинален резултат: {self.hospital.score} т.\nСпасени пациенти: {self.hospital.treated_count}\n\nВъведете вашето име за класацията:",
            parent=self.root
        )
        save_score(name.strip() if name and name.strip() else "Д-р Анонимен", self.hospital.score, self.hospital.treated_count)
        self.show_leaderboard()
        self.root.destroy()

    def show_leaderboard(self):
        scores = load_scores()
        if not scores:
            text = "Все още няма записани резултати."
        else:
            text = "\n".join([f"{i}. {s['name']} — {s['score']} т. (Спасени: {s['treated']})" for i, s in enumerate(scores, 1)])
        messagebox.showinfo("🏆 Топ 5 Дежурни Лекари", text, parent=self.root)

if __name__ == "__main__":
    root = tk.Tk()
    app = TriageApp(root)
    root.mainloop()
