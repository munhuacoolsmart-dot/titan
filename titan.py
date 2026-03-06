import turtle
import time
import random
import os

# --- 1. SETTINGS & FILE I/O ---
screen = turtle.Screen()
screen.setup(800, 600)
screen.bgcolor("#001219")
screen.title("THE TITAN'S BREACH: FINAL DEFENSE")
screen.tracer(0)

def load_score():
    if os.path.exists("highscore.txt"):
        with open("highscore.txt", "r") as f:
            try: return int(f.read())
            except: return 0
    return 0

# Game Constants
GRAVITY = -0.8
player_dy = 0
gold = 200
boss_hp = 100
high_score = load_score()
game_on = True

# --- 2. THE WORLD (PLATFORMS & PADS) ---
platforms = []
build_pads = []

class Platform(turtle.Turtle):
    def __init__(self, x, y, w):
        super().__init__(shape="square")
        self.penup(); self.color("#005f73")
        self.shapesize(1, w/20)
        self.goto(x, y)
        self.width = w
        platforms.append(self)

class BuildPad(turtle.Turtle):
    def __init__(self, x, y):
        super().__init__(shape="circle")
        self.penup(); self.color("#94d2bd")
        self.goto(x, y + 25)
        self.occupied = False
        build_pads.append(self)

# Map Layout
Platform(0, -250, 800)  # Ground
Platform(-220, -100, 160); BuildPad(-220, -100)
Platform(220, 0, 160); BuildPad(220, 0)
Platform(-120, 150, 160); BuildPad(-120, 150)

# --- 3. ACTORS & PARTICLES ---
player = turtle.Turtle(shape="triangle")
player.color("#ee9b00"); player.penup(); player.goto(0, -230)

boss = turtle.Turtle(shape="square")
boss.color("#9b2226"); boss.shapesize(5, 10); boss.penup(); boss.goto(0, 450)

enemies = []
towers = []
particles = []

for _ in range(30):
    p = turtle.Turtle(shape="circle")
    p.shapesize(0.1, 0.1); p.penup(); p.hideturtle()
    p.active = False
    particles.append(p)

class Sentry(turtle.Turtle):
    def __init__(self, x, y):
        super().__init__(shape="classic")
        self.color("#ca6702"); self.penup(); self.goto(x, y+20); self.setheading(90)
        self.cooldown = 0
        
    def scan(self, target_list):
        if self.cooldown > 0: self.cooldown -= 1; return
        # Target enemies first
        for e in target_list:
            if self.distance(e) < 250:
                self.setheading(self.towards(e))
                e.health -= 1
                make_burst(e.xcor(), e.ycor(), "#f72585")
                self.cooldown = 12; return
        # If no enemies, target the Boss
        if self.distance(boss) < 350:
            self.setheading(self.towards(boss))
            global boss_hp; boss_hp -= 1
            make_burst(boss.xcor() + random.randint(-40, 40), boss.ycor()-40, "#fee440")