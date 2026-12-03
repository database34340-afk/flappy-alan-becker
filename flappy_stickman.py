import tkinter as tk
import random
import math

WIDTH, HEIGHT = 450, 650
GRAVITY = 0.45
FLAP_STRENGTH = -8.2
PIPE_SPEED = 4
PIPE_GAP = 165

CHARACTERS = {
    "1": {"name": "The Second Coming", "color": "#FF7300", "hollow": True},
    "2": {"name": "Red", "color": "#EB2D2D", "hollow": False},
    "3": {"name": "Yellow", "color": "#F5CD14", "hollow": False},
    "4": {"name": "Green", "color": "#2DC84B", "hollow": False},
    "5": {"name": "Blue", "color": "#328CF5", "hollow": False},
    "6": {"name": "The Dark Lord", "color": "#EB2D2D", "hollow": True},
}


class FlappyStickmanGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Animator vs. Flappy Bird")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#F2F4F8", highlightthickness=0)
        self.canvas.pack()

        self.char_id = "1"
        self.state = "MENU"  # MENU, PLAYING, GAME_OVER
        self.score = 0
        self.high_score = 0

        self.player_x = 110
        self.player_y = HEIGHT // 2
        self.vel_y = 0
        self.anim_timer = 0
        self.obstacles = []
        self.frame_count = 0

        # Bind controls
        self.root.bind("<space>", self.on_action)
        self.root.bind("<Up>", self.on_action)
        self.canvas.bind("<Button-1>", self.on_action)
        for key in CHARACTERS.keys():
            self.root.bind(key, self.on_char_select)

        self.game_loop()

    def on_char_select(self, event):
        if self.state != "PLAYING" and event.char in CHARACTERS:
            self.char_id = event.char

    def on_action(self, event=None):
        if self.state == "MENU":
            self.start_game()
        elif self.state == "PLAYING":
            self.vel_y = FLAP_STRENGTH
            self.anim_timer = 10
        elif self.state == "GAME_OVER":
            self.state = "MENU"
            self.player_y = HEIGHT // 2
            self.vel_y = 0

    def start_game(self):
        self.state = "PLAYING"
        self.obstacles.clear()
        self.score = 0
        self.player_y = HEIGHT // 2
        self.vel_y = FLAP_STRENGTH
        self.anim_timer = 10
        self.frame_count = 0

    def spawn_obstacle(self):
        gap_y = random.randint(150, HEIGHT - 200)
        self.obstacles.append({"x": WIDTH + 20, "gap_y": gap_y, "passed": False})

    def update(self):
        if self.state != "PLAYING":
            return

        self.frame_count += 1
        self.vel_y += GRAVITY
        self.player_y += self.vel_y
        if self.anim_timer > 0:
            self.anim_timer -= 1

        if self.frame_count % 90 == 1:
            self.spawn_obstacle()

        # Player hitbox
        px1, py1, px2, py2 = self.player_x - 10, self.player_y - 16, self.player_x + 10, self.player_y + 18

        for obs in self.obstacles[:]:
            obs["x"] -= PIPE_SPEED
            ox1 = obs["x"]
            ox2 = obs["x"] + 65
            top_y2 = obs["gap_y"] - PIPE_GAP // 2
            bot_y1 = obs["gap_y"] + PIPE_GAP // 2

            # Collision check
            if px2 > ox1 and px1 < ox2:
                if py1 < top_y2 or py2 > bot_y1:
                    self.state = "GAME_OVER"

            # Score check
            if not obs["passed"] and ox2 < self.player_x:
                obs["passed"] = True
                self.score += 1
                if self.score > self.high_score:
                    self.high_score = self.score

            if ox2 < -20:
                self.obstacles.remove(obs)

        # Ceiling & Taskbar floor collision
        if self.player_y - 18 <= 0 or self.player_y + 18 >= HEIGHT - 45:
            self.state = "GAME_OVER"

    def draw_stickman(self):
        char = CHARACTERS[self.char_id]
        color = char["color"]
        is_dark_lord = self.char_id == "6"
        tilt = max(-25, min(35, self.vel_y * 3.5))
        rad = math.radians(tilt)
        swing = 12 if self.anim_timer > 0 else -6

        hx = self.player_x + math.sin(rad) * 8
        hy = self.player_y - 14

        # Subtle dark/crimson aura for The Dark Lord
        if is_dark_lord:
            pulse = math.sin(self.frame_count * 0.25) * 2
            self.canvas.create_oval(
                hx - 14 - pulse,
                hy - 14 - pulse,
                hx + 14 + pulse,
                hy + 14 + pulse,
                outline="#6E0D15",
                width=2,
            )

        # Head
        fill_color = "#1B1418" if is_dark_lord else ("#F2F4F8" if char["hollow"] else color)
        self.canvas.create_oval(hx - 9, hy - 9, hx + 9, hy + 9, fill=fill_color, outline=color, width=3)

        # Body
        nx, ny = hx, hy + 9
        hip_x = self.player_x - math.sin(rad) * 4
        hip_y = self.player_y + 8
        self.canvas.create_line(nx, ny, hip_x, hip_y, fill=color, width=4)

        # Arms
        sx = (nx + hip_x) / 2
        sy = (ny + hip_y) / 2 - 2
        self.canvas.create_line(sx, sy, sx - 12, sy + swing, fill=color, width=3)
        self.canvas.create_line(sx, sy, sx + 12, sy + swing, fill=color, width=3)

        # Legs
        self.canvas.create_line(hip_x, hip_y, hip_x - 8, hip_y + 14 - (swing // 3), fill=color, width=3)
        self.canvas.create_line(hip_x, hip_y, hip_x + 8, hip_y + 14 + (swing // 3), fill=color, width=3)

    def draw(self):
        self.canvas.delete("all")

        # Background grid
        for x in range(0, WIDTH, 40):
            self.canvas.create_line(x, 0, x, HEIGHT - 45, fill="#E1E4EB")
        for y in range(0, HEIGHT - 45, 40):
            self.canvas.create_line(0, y, WIDTH, y, fill="#E1E4EB")

        self.canvas.create_text(85, 18, text="Adobe Animate - Scene 1", fill="#B0B5C0", font=("Arial", 10))

        # Obstacles
        for obs in self.obstacles:
            x1, x2 = obs["x"], obs["x"] + 65
            top_y2 = obs["gap_y"] - PIPE_GAP // 2
            bot_y1 = obs["gap_y"] + PIPE_GAP // 2

            # Top block
            if top_y2 > 0:
                self.canvas.create_rectangle(x1, 0, x2, top_y2, fill="#373C46", outline="#191C23", width=2)
                self.canvas.create_rectangle(x1 - 4, top_y2 - 16, x2 + 4, top_y2, fill="#DC4141", outline="#191C23", width=2)

            # Bottom block
            if bot_y1 < HEIGHT - 45:
                self.canvas.create_rectangle(x1, bot_y1, x2, HEIGHT - 45, fill="#373C46", outline="#191C23", width=2)
                self.canvas.create_rectangle(x1 - 4, bot_y1, x2 + 4, bot_y1 + 16, fill="#DC4141", outline="#191C23", width=2)

        self.draw_stickman()

        # Desktop Taskbar
        self.canvas.create_rectangle(0, HEIGHT - 45, WIDTH, HEIGHT, fill="#1E232D", outline="")
        self.canvas.create_rectangle(10, HEIGHT - 35, 36, HEIGHT - 9, fill="#0078D7", outline="")
        self.canvas.create_text(WIDTH - 55, HEIGHT - 22, text=f"Score: {self.score}", fill="white", font=("Arial", 11, "bold"))

        # UI States
        if self.state == "MENU":
            char = CHARACTERS[self.char_id]
            self.canvas.create_text(WIDTH // 2, 120, text="FLAPPY STICKMAN", fill="#1E1E23", font=("Arial", 26, "bold"))
            self.canvas.create_text(WIDTH // 2, 165, text=f"Fighter: {char['name']}", fill=char["color"], font=("Arial", 16, "bold"))
            self.canvas.create_text(WIDTH // 2, 200, text="Press [1-6] to switch Stickman", fill="#333333", font=("Arial", 11))
            self.canvas.create_text(WIDTH // 2, 430, text="Press SPACE or CLICK to Start", fill="#1E1E23", font=("Arial", 15, "bold"))

        elif self.state == "PLAYING":
            self.canvas.create_text(WIDTH // 2, 50, text=str(self.score), fill="#1E1E23", font=("Arial", 28, "bold"))

        elif self.state == "GAME_OVER":
            self.canvas.create_rectangle(30, 180, WIDTH - 30, 380, fill="#1E232D", outline="#46505F", width=2)
            self.canvas.create_text(WIDTH // 2, 220, text="ANIMATION CRASHED!", fill="#FF5555", font=("Arial", 20, "bold"))
            self.canvas.create_text(WIDTH // 2, 270, text=f"Score: {self.score}   |   Best: {self.high_score}", fill="white", font=("Arial", 14, "bold"))
            self.canvas.create_text(WIDTH // 2, 330, text="Press SPACE or CLICK for Menu", fill="#C8CDD7", font=("Arial", 11))

    def game_loop(self):
        self.update()
        self.draw()
        self.root.after(16, self.game_loop)  # ~60 FPS


if __name__ == "__main__":
    root = tk.Tk()
    game = FlappyStickmanGame(root)
    root.mainloop()