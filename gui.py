import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import math
from hospital import Hospital
from storage import save_score, load_scores

GAME_DURATION = 60  # 60 секунди смяна в реално време

class InteractiveTriageGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Emergency Room: Triage — Live Action")
        self.root.geometry("900x640")
        self.root.configure(bg="#11111b")
        self.root.resizable(False, False)

        self.hospital = Hospital(max_beds=4)
        self.hospital.admit_patient()
        self.hospital.admit_patient()

        # Позиция и състояние на доктора
        self.doc_x = 450.0
        self.doc_y = 340.0
        self.doc_speed = 5.5
        self.medkits = 3
        self.keys_pressed = set()

        # Таймери и състояния
        self.time_left = float(GAME_DURATION)
        self.spawn_timer = 4.0
        self.medkit_pos = (450, 480)
        self.ecg_phase = 0.0
        self.siren_tick = 0
        self.ambulance_x = -120
        self.game_over = False

        # Състояние на мини-играта (Дефибрилатор)
        self.minigame_active = False
        self.minigame_pid = None
        self.cursor_pos = 0.0
        self.cursor_dir = 1
        self.target_start = 0.40
        self.target_end = 0.62

        # Координати на 4-те легла
        self.bed_coords = [
            (170, 170),
            (360, 170),
            (550, 170),
            (740, 170),
        ]

        self.canvas = tk.Canvas(self.root, width=900, height=640, bg="#181825", highlightthickness=0)
        self.canvas.pack()

        # Управление с клавиатура и мишка
        self.root.bind("<KeyPress>", self.on_key_down)
        self.root.bind("<KeyRelease>", self.on_key_up)
        self.canvas.bind("<Button-1>", self.on_click)

        self.last_time = None
        self.game_loop()

    def on_key_down(self, event):
        key = event.keysym.lower()
        self.keys_pressed.add(key)

        if key == "space" and not self.game_over:
            if self.minigame_active:
                self.resolve_minigame()
            else:
                self.try_interact()

    def on_key_up(self, event):
        key = event.keysym.lower()
        self.keys_pressed.discard(key)

    def on_click(self, event):
        if self.game_over:
            return
        if self.minigame_active:
            self.resolve_minigame()
            return
        # Клик върху легло придвижва доктора и опитва взаимодействие
        for idx, (bx, by) in enumerate(self.bed_coords):
            if abs(event.x - bx) < 70 and abs(event.y - by) < 85:
                self.doc_x, self.doc_y = float(bx), float(by + 75)
                self.try_interact()
                return

    def get_nearest_bed_index(self):
        best_idx = None
        best_dist = 115.0
        for idx, (bx, by) in enumerate(self.bed_coords):
            dist = math.hypot(self.doc_x - bx, self.doc_y - (by + 55))
            if dist < best_dist:
                best_dist = dist
                best_idx = idx
        return best_idx

    def try_interact(self):
        idx = self.get_nearest_bed_index()
        if idx is None or idx >= len(self.hospital.patients):
            return
        if self.medkits <= 0:
            return

        patient = self.hospital.patients[idx]
        self.minigame_active = True
        self.minigame_pid = patient.id
        self.cursor_pos = 0.0
        self.cursor_dir = 1
        # По-тежките случаи имат по-тясна зелена зона
        width = max(0.14, 0.28 - patient.severity * 0.03)
        self.target_start = random.uniform(0.25, 0.75 - width)
        self.target_end = self.target_start + width

    def resolve_minigame(self):
        self.minigame_active = False
        self.medkits -= 1
        hit = self.target_start <= self.cursor_pos <= self.target_end

        if hit:
            self.hospital.treat_patient(self.minigame_pid)
        else:
            # При пропуск пациентът се стабилизира частично, но губи малко живот
            for p in self.hospital.patients:
                if p.id == self.minigame_pid:
                    p.health = max(5, p.health - 12)
                    p.stabilized = True
                    break

    def update(self, dt):
        if self.game_over:
            return

        self.time_left -= dt
        if self.time_left <= 0:
            self.time_left = 0
            self.finish_game()
            return

        self.ecg_phase += dt * 8.0
        self.siren_tick += 1

        # Анимация на линейка при нов пациент
        if self.ambulance_x > -120:
            self.ambulance_x += 260 * dt
            if self.ambulance_x > 960:
                self.ambulance_x = -120

        # Ако мини-играта е активна, движим стрелката
        if self.minigame_active:
            self.cursor_pos += self.cursor_dir * dt * 1.45
            if self.cursor_pos >= 1.0:
                self.cursor_pos = 1.0
                self.cursor_dir = -1
            elif self.cursor_pos <= 0.0:
                self.cursor_pos = 0.0
                self.cursor_dir = 1
            return

        # Движение на доктора (WASD или стрелки)
        speed = self.doc_speed * (1.45 if ("shift_l" in self.keys_pressed or "shift_r" in self.keys_pressed) else 1.0)
        dx = dy = 0.0
        if "w" in self.keys_pressed or "up" in self.keys_pressed:
            dy -= 1
        if "s" in self.keys_pressed or "down" in self.keys_pressed:
            dy += 1
        if "a" in self.keys_pressed or "left" in self.keys_pressed:
            dx -= 1
        if "d" in self.keys_pressed or "right" in self.keys_pressed:
            dx += 1

        if dx != 0 or dy != 0:
            length = math.hypot(dx, dy)
            self.doc_x = max(50, min(850, self.doc_x + (dx / length) * speed))
            self.doc_y = max(220, min(580, self.doc_y + (dy / length) * speed))

        # Взимане на медикаменти (Аптечка)
        if self.medkit_pos:
            mx, my = self.medkit_pos
            if math.hypot(self.doc_x - mx, self.doc_y - my) < 42:
                self.medkits = min(5, self.medkits + 2)
                self.medkit_pos = (random.randint(120, 780), random.randint(320, 560))

        # Намаляване на живота на пациентите в реално време
        for p in list(self.hospital.patients):
            decay_rate = 2.2 if p.stabilized else (3.5 + p.severity * 0.9)
            p.health -= decay_rate * dt
            if p.health <= 0:
                self.hospital.patients.remove(p)
                self.hospital.lost_count += 1
                self.hospital.score = max(0, self.hospital.score - 250)

        # Идване на нови пациенти с линейка
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_timer = random.uniform(4.5, 7.0)
            if len(self.hospital.patients) < self.hospital.max_beds:
                self.hospital.admit_patient()
                self.ambulance_x = -80

    def draw(self):
        c = self.canvas
        c.delete("all")

        # Под на спешното отделение (мрежа от плочки)
        for x in range(0, 900, 60):
            c.create_line(x, 70, x, 640, fill="#1e1e2e")
        for y in range(70, 640, 60):
            c.create_line(0, y, 900, y, fill="#1e1e2e")

        # Горна информационна лента
        c.create_rectangle(0, 0, 900, 68, fill="#11111b", outline="")
        c.create_text(20, 34, anchor="w", text="🏥 EMERGENCY ROOM: LIVE TRIAGE", fill="#cdd6f4", font=("Segoe UI", 13, "bold"))
        c.create_text(
            880, 34, anchor="e",
            text=f"⏱ {int(self.time_left)}с   |   💊 Заряди: {self.medkits}/5   |   🏆 Точки: {self.hospital.score}   |   ✅ {self.hospital.treated_count}   ❌ {self.hospital.lost_count}",
            fill="#a6e3a1", font=("Segoe UI", 11, "bold")
        )

        # Линейка отгоре при спешен прием
        if self.ambulance_x > -120:
            ax = self.ambulance_x
            c.create_rectangle(ax, 76, ax + 90, 106, fill="#f5e0dc", outline="#f38ba8", width=2)
            c.create_text(ax + 45, 91, text="🚑 СПЕШНО", fill="#11111b", font=("Segoe UI", 8, "bold"))
            siren_color = "#f38ba8" if (self.siren_tick // 6) % 2 == 0 else "#89b4fa"
            c.create_oval(ax + 38, 70, ax + 52, 80, fill=siren_color, outline="")

        nearest = self.get_nearest_bed_index()

        # Рисуване на 4-те болнични легла
        for idx, (bx, by) in enumerate(self.bed_coords):
            is_near = (idx == nearest)
            border = "#f9e2af" if is_near else "#45475a"
            c.create_rectangle(bx - 65, by - 55, bx + 65, by + 65, fill="#282839", outline=border, width=3 if is_near else 1)
            c.create_text(bx, by - 42, text=f"ЛЕГЛО #{idx + 1}", fill="#a6adc8", font=("Segoe UI", 8, "bold"))

            if idx < len(self.hospital.patients):
                p = self.hospital.patients[idx]
                pct = max(0.0, min(1.0, p.health / p.max_health))
                hp_color = "#a6e3a1" if pct > 0.5 else "#f9e2af" if pct > 0.25 else "#f38ba8"

                # Човече на леглото
                c.create_oval(bx - 12, by - 25, bx + 12, by - 1, fill=hp_color, outline="")
                c.create_rectangle(bx - 16, by + 2, bx + 16, by + 26, fill="#89b4fa" if p.stabilized else "#f38ba8", outline="")

                # Диагноза
                short_name = p.condition[:16] + ".." if len(p.condition) > 16 else p.condition
                c.create_text(bx, by + 38, text=short_name, fill="#cdd6f4", font=("Segoe UI", 8, "bold"))

                # Лента за живот
                c.create_rectangle(bx - 52, by + 48, bx + 52, by + 58, fill="#11111b", outline="")
                c.create_rectangle(bx - 52, by + 48, bx - 52 + int(104 * pct), by + 58, fill=hp_color, outline="")

                # Пулсираща ЕКГ линия над леглото
                points = []
                freq = 2.2 if pct < 0.35 else 1.2
                for px in range(-45, 46, 6):
                    wave = math.sin((px * 0.15) + self.ecg_phase * freq) * (10 if pct < 0.35 else 5)
                    points.extend([bx + px, by - 68 + wave])
                c.create_line(points, fill=hp_color, width=2)

                if is_near and not self.minigame_active:
                    hint = "[SPACE] ДЕФИБРИЛАТОР" if self.medkits > 0 else "НЯМА ЗАРЯДИ!"
                    c.create_text(bx, by + 78, text=hint, fill="#f9e2af" if self.medkits > 0 else "#f38ba8", font=("Segoe UI", 8, "bold"))
            else:
                c.create_text(bx, by + 5, text="СВОБОДНО", fill="#585b70", font=("Segoe UI", 9, "bold"))

        # Аптечка на пода
        if self.medkit_pos:
            mx, my = self.medkit_pos
            c.create_rectangle(mx - 18, my - 14, mx + 18, my + 14, fill="#f38ba8", outline="#ffffff", width=2)
            c.create_rectangle(mx - 3, my - 9, mx + 3, my + 9, fill="#ffffff", outline="")
            c.create_rectangle(mx - 9, my - 3, mx + 9, my + 3, fill="#ffffff", outline="")
            c.create_text(mx, my + 24, text="+2 ЗАРЯДА", fill="#f38ba8", font=("Segoe UI", 8, "bold"))

        # Докторът (играчът)
        dx, dy = self.doc_x, self.doc_y
        c.create_oval(dx - 22, dy - 22, dx + 22, dy + 22, fill="#89b4fa", outline="#ffffff", width=2)
        c.create_text(dx, dy, text="👨‍⚕️", font=("Segoe UI", 16))
        c.create_text(dx, dy + 32, text="Д-р Ти", fill="#89b4fa", font=("Segoe UI", 8, "bold"))

        # Мини-игра: Дефибрилатор (Overlay)
        if self.minigame_active:
            c.create_rectangle(220, 270, 680, 410, fill="#11111b", outline="#f9e2af", width=3)
            c.create_text(450, 298, text="⚡ ДЕФИБРИЛАТОР: Натисни [SPACE] в зелената зона!", fill="#f9e2af", font=("Segoe UI", 11, "bold"))

            bar_x1, bar_x2 = 260, 640
            bar_w = bar_x2 - bar_x1
            c.create_rectangle(bar_x1, 330, bar_x2, 365, fill="#313244", outline="#cdd6f4")

            # Зелена целева зона
            zx1 = bar_x1 + int(bar_w * self.target_start)
            zx2 = bar_x1 + int(bar_w * self.target_end)
            c.create_rectangle(zx1, 330, zx2, 365, fill="#a6e3a1", outline="")

            # Движеща се стрелка
            cx = bar_x1 + int(bar_w * self.cursor_pos)
            c.create_rectangle(cx - 4, 322, cx + 4, 373, fill="#f38ba8", outline="#ffffff")

        # Подсказка за управлението долу
        c.create_text(
            450, 622,
            text="Управление: [WASD / Стрелки] Движение  |  [SHIFT] Спринт  |  [SPACE / Клик] Лекувай  |  Събирай аптечките!",
            fill="#9399b2", font=("Segoe UI", 9)
        )

    def game_loop(self):
        now = self.root.tk.call("clock", "milliseconds") / 1000.0
        if self.last_time is None:
            self.last_time = now
        dt = min(0.05, now - self.last_time)
        self.last_time = now

        self.update(dt)
        self.draw()

        if not self.game_over:
            self.root.after(16, self.game_loop)  # ~60 FPS

    def finish_game(self):
        self.game_over = True
        name = simpledialog.askstring(
            "Край на смяната!",
            f"Времето изтече!\nТочки: {self.hospital.score}\nСпасени пациенти: {self.hospital.treated_count}\n\nВъведете име за класацията:",
            parent=self.root
        )
        save_score(name.strip() if name and name.strip() else "Д-р Анонимен", self.hospital.score, self.hospital.treated_count)
        scores = load_scores()
        board = "\n".join([f"{i}. {s['name']} — {s['score']} т. (Спасени: {s['treated']})" for i, s in enumerate(scores, 1)])
        messagebox.showinfo("🏆 Топ 5 Дежурни Лекари", board, parent=self.root)
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = InteractiveTriageGame(root)
    root.mainloop()
