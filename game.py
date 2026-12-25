import math
import random
import tkinter as tk

WIDTH = 960
HEIGHT = 540
WAVES = 50
BG = "#090e21"

WEAPONS = {
    "pistol": {
        "name": "Пистолет",
        "price": 0,
        "damage": 1,
        "cooldown": 0.24,
        "speed": 640,
        "pellets": 1,
        "spread": 0,
        "color": "#9cfaff",
    },
    "shotgun": {
        "name": "Дробовик",
        "price": 18000,
        "damage": 1,
        "cooldown": 0.62,
        "speed": 560,
        "pellets": 5,
        "spread": 0.30,
        "color": "#ffd166",
    },
    "plasma": {
        "name": "Плазменная пушка",
        "price": 35000,
        "damage": 4,
        "cooldown": 0.48,
        "speed": 520,
        "pellets": 1,
        "spread": 0,
        "color": "#c084fc",
    },
    "minigun": {
        "name": "Миниган",
        "price": 50000,
        "damage": 1,
        "cooldown": 0.075,
        "speed": 760,
        "pellets": 1,
        "spread": 0.045,
        "color": "#7dff8a",
    },
}

class SpaceShoot:
    def __init__(self, root):
        self.root = root
        self.root.title("MoonStyleStudio")
        self.root.resizable(False, False)
        self.root.configure(bg="#060814")

        self.mode = "menu"
        self.player = None
        self.enemies = []
        self.bullets = []
        self.keys = set()
        self.mouse_x = WIDTH / 2 + 100
        self.mouse_y = HEIGHT / 2
        self.mouse_down = False

        self.wave = 0
        self.coins = 0
        self.remaining = 0
        self.spawn_timer = 0
        self.wave_delay = 0
        self.last_time = 0

        self.stars = [
            (
                random.uniform(0, WIDTH),
                random.uniform(0, HEIGHT),
                random.uniform(0.8, 1.7),
            )
            for _ in range(110)
        ]

        header = tk.Frame(root, bg="#060814")
        header.pack(fill="x", padx=10, pady=(8, 6))

        tk.Label(
            header,
            text="MoonStyleStudio",
            font=("Arial", 14, "bold"),
            fg="#eef4ff",
            bg="#060814",
        ).pack(side="left")

        self.hud_label = tk.Label(
            header,
            text="АРЕНА",
            font=("Arial", 11),
            fg="#a9c8f2",
            bg="#060814",
        )
        self.hud_label.pack(side="left", expand=True)

        self.shop_button = tk.Button(
            header,
            text="Магазин",
            command=self.toggle_shop,
            font=("Arial", 10),
            fg="white",
            bg="#193454",
            activebackground="#28517c",
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=5,
            state="disabled",
        )
        self.shop_button.pack(side="right")

        self.arena = tk.Frame(
            root,
            bg=BG,
            highlightbackground="#365378",
            highlightthickness=1,
        )
        self.arena.pack(padx=10, pady=(0, 10))

        self.canvas = tk.Canvas(
            self.arena,
            width=WIDTH,
            height=HEIGHT,
            bg=BG,
            highlightthickness=0,
        )
        self.canvas.pack()

        self.overlay = tk.Frame(self.arena, bg="#101827")
        self.overlay_panel = tk.Frame(
            self.overlay,
            bg="#101827",
            highlightbackground="#426c9e",
            highlightthickness=1,
            padx=22,
            pady=16,
        )
        self.overlay_panel.place(relx=0.5, rely=0.5, anchor="center")

        self.overlay_title = tk.Label(
            self.overlay_panel,
            text="",
            font=("Arial", 22, "bold"),
            fg="#73e8ff",
            bg="#101827",
        )
        self.overlay_title.pack(pady=(0, 6))

        self.overlay_text = tk.Label(
            self.overlay_panel,
            text="",
            font=("Arial", 11),
            fg="#eef4ff",
            bg="#101827",
            wraplength=560,
            justify="center",
        )
        self.overlay_text.pack(pady=(0, 10))

        self.actions = tk.Frame(self.overlay_panel, bg="#101827")
        self.actions.pack()

        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.root.bind_all("<ButtonRelease-1>", self.on_mouse_up)
        self.root.bind_all("<KeyPress>", self.on_key_down)
        self.root.bind_all("<KeyRelease>", self.on_key_up)

        self.show_screen("menu")
        self.draw()
        self.root.after(16, self.frame)

    def make_button(self, text, command, disabled=False):
        button = tk.Button(
            self.actions,
            text=text,
            command=command,
            font=("Arial", 10),
            fg="white",
            bg="#193454",
            activebackground="#28517c",
            activeforeground="white",
            disabledforeground="#8b96a5",
            relief="flat",
            padx=9,
            pady=5,
            state="disabled" if disabled else "normal",
        )
        button.pack(pady=3)
        return button

    def show_screen(self, mode):
        self.mode = mode
        self.mouse_down = False
        self.keys.clear()

        self.actions.destroy()
        self.actions = tk.Frame(self.overlay_panel, bg="#101827")
        self.actions.pack()

        if mode == "play":
            self.overlay.place_forget()
            self.shop_button.config(state="normal", text="Магазин")
            return

        self.overlay.place(x=0, y=0, relwidth=1, relheight=1)

        if mode == "menu":
            self.overlay_title.config(text="MoonStyleStudio")
            self.overlay_text.config(
                text="Пройди 50 волн и выживи!\n"
                     "WASD или стрелки — движение, мышь — прицел и стрельба.\n"
                     "E — магазин, Esc — пауза."
            )
            self.make_button("Запустить игру", self.start_game)
            self.shop_button.config(state="disabled", text="Магазин")

        elif mode == "pause":
            self.overlay_title.config(text="ПАУЗА")
            self.overlay_text.config(text="Бой остановлен.")
            self.make_button(
                "Продолжить игру",
                lambda: self.show_screen("play"),
            )
            self.make_button("Начать заново", self.start_game)
            self.shop_button.config(state="disabled", text="Магазин")

        elif mode == "shop":
            self.overlay_title.config(text="МАГАЗИН")
            self.overlay_text.config(text=f"Монеты: {self.coins}")
            self.shop_button.config(state="normal", text="Вернуться")
            self.build_shop()

        elif mode == "lose":
            self.overlay_title.config(text="ПОРАЖЕНИЕ")
            self.overlay_text.config(
                text=f"Ты дошёл до волны {self.wave} из {WAVES}."
            )
            self.make_button("Начать заново", self.start_game)
            self.shop_button.config(state="disabled", text="Магазин")

        elif mode == "win":
            self.overlay_title.config(text="ПОБЕДА!")
            self.overlay_text.config(text="Ты прошёл все 50 волн!")
            self.make_button("Играть снова", self.start_game)
            self.shop_button.config(state="disabled", text="Магазин")

    def build_shop(self):
        damage_cost = 4000 + (self.player["damage"] - 1) * 3000
        rate_cost = 5000 + self.player["rate_level"] * 4000

        self.make_button(
            "Ремонт +35 · 3000 монет",
            lambda: self.buy_upgrade(
                3000,
                lambda: self.player.update(
                    hp=min(100, self.player["hp"] + 35)
                ),
            ),
            disabled=self.player["hp"] >= 100 or self.coins < 3000,
        )

        self.make_button(
            f"Урон +1 · {damage_cost} монет",
            lambda: self.buy_upgrade(
                damage_cost,
                lambda: self.player.update(
                    damage=self.player["damage"] + 1
                ),
            ),
            disabled=self.coins < damage_cost,
        )

        self.make_button(
            f"Скорострельность · {rate_cost} монет",
            lambda: self.buy_upgrade(
                rate_cost,
                lambda: self.player.update(
                    rate_level=self.player["rate_level"] + 1
                ),
            ),
            disabled=(
                self.player["rate_level"] >= 7
                or self.coins < rate_cost
            ),
        )

        self.make_button("— ОРУЖИЕ —", lambda: None, disabled=True)

        for weapon_id in ("pistol", "shotgun", "plasma", "minigun"):
            self.add_weapon_button(weapon_id)

        self.make_button(
            "Вернуться в игру",
            lambda: self.show_screen("play"),
        )

    def add_weapon_button(self, weapon_id):
        weapon = WEAPONS[weapon_id]
        owned = weapon_id in self.player["owned_weapons"]
        equipped = self.player["weapon_id"] == weapon_id

        if equipped:
            label = f"{weapon['name']} — выбрано"
        elif owned:
            label = f"Выбрать: {weapon['name']}"
        else:
            label = f"Купить: {weapon['name']} — {weapon['price']} монет"

        disabled = equipped or (
            not owned and self.coins < weapon["price"]
        )

        def select_weapon():
            if weapon_id in self.player["owned_weapons"]:
                self.player["weapon_id"] = weapon_id
            else:
                if self.coins < weapon["price"]:
                    return

                self.coins -= weapon["price"]
                self.player["owned_weapons"].add(weapon_id)
                self.player["weapon_id"] = weapon_id

            self.show_screen("shop")

        self.make_button(label, select_weapon, disabled=disabled)

    def buy_upgrade(self, price, apply):
        if self.mode != "shop" or self.coins < price:
            return

        self.coins -= price
        apply()
        self.show_screen("shop")

    def start_game(self):
        self.player = {
            "x": WIDTH / 2,
            "y": HEIGHT / 2,
            "hp": 100,
            "damage": 1,
            "rate_level": 0,
            "cooldown": 0,
            "shield": 0,
            "weapon_id": "pistol",
            "owned_weapons": {"pistol"},
        }

        self.enemies = []
        self.bullets = []
        self.coins = 0
        self.wave = 0

        self.next_wave()
        self.show_screen("play")

    def next_wave(self):
        self.wave += 1
        self.remaining = 4 + math.floor(self.wave * 0.65)
        self.spawn_timer = 0.35
        self.wave_delay = 1.2

    def spawn_enemy(self):
        side = random.randrange(4)

        if side < 2:
            x = -20 if side == 0 else WIDTH + 20
            y = random.uniform(0, HEIGHT)
        else:
            x = random.uniform(0, WIDTH)
            y = -20 if side == 2 else HEIGHT + 20

        boss = self.wave % 5 == 0 and self.remaining == 1

        self.enemies.append({
            "x": x,
            "y": y,
            "boss": boss,
            "r": 29 if boss else random.uniform(12, 17),
            "hp": (
                8 + self.wave
                if boss
                else 1 + math.floor((self.wave - 1) / 7)
            ),
            "speed": (
                43 if boss else random.uniform(56, 84)
            ) + self.wave * 1.4,
        })

    def shoot(self):
        player = self.player
        weapon = WEAPONS[player["weapon_id"]]
        base_angle = math.atan2(
            self.mouse_y - player["y"],
            self.mouse_x - player["x"],
        )

        for i in range(weapon["pellets"]):
            if weapon["pellets"] == 1:
                offset = (random.random() - 0.5) * weapon["spread"]
            else:
                offset = (
                    i / (weapon["pellets"] - 1) - 0.5
                ) * weapon["spread"]

            angle = base_angle + offset

            self.bullets.append({
                "x": player["x"] + math.cos(angle) * 18,
                "y": player["y"] + math.sin(angle) * 18,
                "vx": math.cos(angle) * weapon["speed"],
                "vy": math.sin(angle) * weapon["speed"],
                "damage": player["damage"] * weapon["damage"],
                "color": weapon["color"],
            })

        rate_multiplier = max(
            0.45,
            1 - player["rate_level"] * 0.08,
        )
        player["cooldown"] = max(
            0.045,
            weapon["cooldown"] * rate_multiplier,
        )

    def update(self, dt):
        player = self.player

        right = "d" in self.keys or "right" in self.keys
        left = "a" in self.keys or "left" in self.keys
        down = "s" in self.keys or "down" in self.keys
        up = "w" in self.keys or "up" in self.keys

        dx = int(right) - int(left)
        dy = int(down) - int(up)
        length = math.hypot(dx, dy) or 1

        player["x"] = max(
            15,
            min(WIDTH - 15, player["x"] + dx / length * 260 * dt),
        )
        player["y"] = max(
            15,
            min(HEIGHT - 15, player["y"] + dy / length * 260 * dt),
        )
        player["shield"] = max(0, player["shield"] - dt)
        player["cooldown"] = max(0, player["cooldown"] - dt)

        if self.mouse_down and player["cooldown"] <= 0:
            self.shoot()

        if self.remaining > 0:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self.spawn_enemy()
                self.remaining -= 1
                self.spawn_timer = max(0.13, 0.65 - self.wave * 0.01)

        for enemy in self.enemies:
            angle = math.atan2(
                player["y"] - enemy["y"],
                player["x"] - enemy["x"],
            )
            enemy["x"] += math.cos(angle) * enemy["speed"] * dt
            enemy["y"] += math.sin(angle) * enemy["speed"] * dt

        for bullet in self.bullets[:]:
            bullet["x"] += bullet["vx"] * dt
            bullet["y"] += bullet["vy"] * dt

            if (
                bullet["x"] < 0 or bullet["x"] > WIDTH
                or bullet["y"] < 0 or bullet["y"] > HEIGHT
            ):
                self.bullets.remove(bullet)
                continue

            hit_enemy = None

            for enemy in self.enemies:
                distance = math.hypot(
                    enemy["x"] - bullet["x"],
                    enemy["y"] - bullet["y"],
                )
                if distance < enemy["r"] + 4:
                    hit_enemy = enemy
                    break

            if hit_enemy is not None:
                hit_enemy["hp"] -= bullet["damage"]

                if hit_enemy["hp"] <= 0:
                    self.coins += 1000
                    self.enemies.remove(hit_enemy)

                self.bullets.remove(bullet)

        for enemy in self.enemies:
            distance = math.hypot(
                player["x"] - enemy["x"],
                player["y"] - enemy["y"],
            )

            if player["shield"] <= 0 and distance < enemy["r"] + 13:
                damage = 24 if enemy["boss"] else 12
                player["hp"] = max(0, player["hp"] - damage)
                player["shield"] = 0.85

                if player["hp"] == 0:
                    self.show_screen("lose")
                    return

        if self.remaining == 0 and not self.enemies:
            if self.wave == WAVES:
                self.show_screen("win")
            else:
                self.wave_delay -= dt
                if self.wave_delay <= 0:
                    self.coins += 5
                    self.next_wave()

    def draw_circle(self, x, y, radius, color):
        self.canvas.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill=color,
            outline="",
        )

    def draw(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(
            0,
            0,
            WIDTH,
            HEIGHT,
            fill=BG,
            outline="",
        )

        for x, y, radius in self.stars:
            self.draw_circle(x, y, radius, "#44577c")

        if self.player is None:
            return

        for bullet in self.bullets:
            self.draw_circle(
                bullet["x"],
                bullet["y"],
                4,
                bullet["color"],
            )

        for enemy in self.enemies:
            color = "#f4a34f" if enemy["boss"] else "#e95d84"
            self.draw_circle(
                enemy["x"],
                enemy["y"],
                enemy["r"],
                color,
            )
            self.draw_circle(
                enemy["x"],
                enemy["y"],
                enemy["r"] * 0.4,
                "#421a37",
            )

        player = self.player
        angle = math.atan2(
            self.mouse_y - player["y"],
            self.mouse_x - player["x"],
        )

        local_points = [(19, 0), (-12, -11), (-7, 0), (-12, 11)]
        points = []

        for px, py in local_points:
            rotated_x = px * math.cos(angle) - py * math.sin(angle)
            rotated_y = px * math.sin(angle) + py * math.cos(angle)
            points.extend([
                player["x"] + rotated_x,
                player["y"] + rotated_y,
            ])

        player_color = (
            "#70e8ff" if player["shield"] <= 0 else "#b5f5ff"
        )
        self.canvas.create_polygon(
            points,
            fill=player_color,
            outline="#d8fbff",
        )

        cleared = (
            self.mode == "play"
            and self.remaining == 0
            and not self.enemies
        )
        weapon_name = WEAPONS[player["weapon_id"]]["name"]

        hud = (
            f"Волна {self.wave}/{WAVES} · "
            f"HP {player['hp']} · "
            f"Монеты: {self.coins} · "
            f"{weapon_name}"
        )

        if cleared:
            hud += " · Волна пройдена"

        self.hud_label.config(text=hud)

    def on_mouse_move(self, event):
        self.mouse_x = event.x
        self.mouse_y = event.y

    def on_mouse_down(self, event):
        if self.mode != "play":
            return

        self.mouse_x = event.x
        self.mouse_y = event.y
        self.mouse_down = True
        self.canvas.focus_set()

    def on_mouse_up(self, _event):
        self.mouse_down = False

    def on_key_down(self, event):
        key = event.keysym.lower()

        if key in (
            "w", "a", "s", "d",
            "up", "down", "left", "right",
        ):
            if self.mode == "play":
                self.keys.add(key)

        if key == "escape":
            if self.mode == "play":
                self.show_screen("pause")
            elif self.mode in ("pause", "shop"):
                self.show_screen("play")

        if key == "e":
            if self.mode == "play":
                self.show_screen("shop")
            elif self.mode == "shop":
                self.show_screen("play")

    def on_key_up(self, event):
        self.keys.discard(event.keysym.lower())

    def toggle_shop(self):
        if self.mode == "play":
            self.show_screen("shop")
        elif self.mode == "shop":
            self.show_screen("play")

    def frame(self):
        now = self.root.tk.call("clock", "milliseconds") / 1000

        if self.last_time == 0:
            dt = 0
        else:
            dt = min(0.033, now - self.last_time)

        self.last_time = now

        if self.mode == "play":
            self.update(dt)

        self.draw()
        self.root.after(16, self.frame)

if __name__ == "__main__":
    root = tk.Tk()
    game = SpaceShoot(root)
    root.mainloop()
