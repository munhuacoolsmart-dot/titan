import turtle
import time
import random
import os

# --- 1. SETTINGS & FILE I/O ---
screen = turtle.Screen()
screen.setup(800, 600)
screen.bgcolor("#001219")
screen.title("THE TITAN'S BREACH: OVERDRIVE")
screen.tracer(0)

def load_score():
    if os.path.exists("highscore.txt"):
        with open("highscore.txt", "r") as f:
            try: return int(f.read())
            except: return 0
    return 0

# Game Constants
GRAVITY = -0.8
gold = 250
boss_hp = 100
high_score = load_score()
game_on = True
wave_timer = 0

# --- 2. THE WORLD ---
platforms, build_pads = [], []

class Platform(turtle.Turtle):
    def __init__(self, x, y, w):
        super().__init__(shape="square")
        self.penup(); self.color("#005f73")
        self.shapesize(1, w/20); self.goto(x, y)
        self.width = w; platforms.append(self)

class BuildPad(turtle.Turtle):
    def __init__(self, x, y):
        super().__init__(shape="circle")
        self.penup(); self.color("#94d2bd")
        self.goto(x, y + 25); self.occupied = False
        build_pads.append(self)

# Map Layout
Platform(0, -250, 800)
Platform(-220, -100, 160); BuildPad(-220, -100)
Platform(220, 0, 160); BuildPad(220, 0)
Platform(-120, 150, 160); BuildPad(-120, 150)

# --- 3. ACTORS & PARTICLES ---
player = turtle.Turtle(shape="triangle")
player.color("#ee9b00"); player.penup(); player.goto(0, -230)
player.dy = 0
player.jump_count = 0 # FOR DOUBLE JUMP

boss = turtle.Turtle(shape="square")
boss.color("#9b2226"); boss.shapesize(5, 10); boss.penup(); boss.goto(0, 450)

enemies, towers, particles = [], [], []

for _ in range(30):
    p = turtle.Turtle(shape="circle")
    p.shapesize(0.1, 0.1); p.penup(); p.hideturtle()
    p.active = False; p.speed_val = 0; particles.append(p)

class Sentry(turtle.Turtle):
    def __init__(self, x, y):
        super().__init__(shape="classic")
        self.color("#ca6702"); self.penup(); self.goto(x, y+20); self.setheading(90)
        self.cooldown = 0
        
    def scan(self, target_list):
        if self.cooldown > 0: self.cooldown -= 1; return
        for e in target_list:
            if self.distance(e) < 250:
                self.setheading(self.towards(e))
                e.health -= 1; make_burst(e.xcor(), e.ycor(), "#f72585")
                self.cooldown = 10; return
        if self.distance(boss) < 350:
            self.setheading(self.towards(boss))
            global boss_hp; boss_hp -= 1
            make_burst(boss.xcor() + random.randint(-40, 40), boss.ycor()-40, "#fee440")
            self.cooldown = 15

# --- 4. FUNCTIONS ---
def make_burst(x, y, color):
    count = 0
    for p in particles:
        if not p.active and count < 6:
            p.goto(x, y); p.color(color); p.active = True
            p.setheading(random.randint(0, 360))
            p.speed_val = random.randint(4, 10); p.showturtle()
            count += 1

def update_particles():
    for p in particles:
        if p.active:
            p.forward(p.speed_val); p.speed_val *= 0.8
            if p.speed_val < 0.5: p.active = False; p.hideturtle()

def jump():
    if player.jump_count < 2: # DOUBLE JUMP LOGIC
        player.dy = 15
        player.jump_count += 1

def build():
    global gold
    for pad in build_pads:
        if player.distance(pad) < 50 and not pad.occupied and gold >= 60:
            towers.append(Sentry(pad.xcor(), pad.ycor()))
            pad.occupied = True; gold -= 60; make_burst(pad.xcor(), pad.ycor(), "white")

def repair():
    global gold, boss_hp
    if gold >= 50 and boss_hp < 100:
        gold -= 50; boss_hp = min(100, boss_hp + 5)
        make_burst(player.xcor(), player.ycor(), "#00ff00")

screen.listen()
screen.onkeypress(jump, "space")
screen.onkeypress(lambda: player.setx(player.xcor()-25), "Left")
screen.onkeypress(lambda: player.setx(player.xcor()+25), "Right")
screen.onkeypress(build, "b")
screen.onkeypress(repair, "r")

# --- 5. MAIN LOOP ---
ui = turtle.Turtle(); ui.hideturtle(); ui.penup(); ui.color("white")

while game_on:
    # Physics & Gravity
    player.dy += GRAVITY
    player.sety(player.ycor() + player.dy)
    
    for p in platforms:
        if abs(player.xcor() - p.xcor()) < p.width/2 + 15:
            if player.ycor() - 15 < p.ycor() + 10 and player.dy < 0:
                player.sety(p.ycor() + 20); player.dy = 0; player.jump_count = 0

    # Wave Difficulty Scaling
    # Spawn rate increases as Boss HP drops
    spawn_chance = 0.02 + (100 - boss_hp) * 0.0005
    if random.random() < spawn_chance:
        e = turtle.Turtle(shape="circle"); e.color("#bc4749"); e.penup()
        e.goto(random.randint(-350, 350), 250); e.health = 2; enemies.append(e)

    update_particles()
    for t in towers: t.scan(enemies)

    # Enemy Logic
    for e in enemies[:]:
        e.sety(e.ycor() - (2 + (100 - boss_hp) * 0.02)) # Enemies get faster
        if e.health <= 0 or e.ycor() < -280:
            if e.health <= 0: gold += 20
            else: gold -= 15
            e.hideturtle(); enemies.remove(e)

    # UI & States
    ui.clear(); ui.goto(-380, 260)
    ui.write(f"GOLD: {gold} | TITAN: {boss_hp}% | HI: {high_score}", font=("Courier", 14, "bold"))

    if boss_hp <= 0 or gold < 0:
        game_on = False
        msg = "TITAN DEFEATED!" if boss_hp <= 0 else "DEFENSE BREACHED!"
        ui.goto(0, 0); ui.write(msg, align="center", font=("Courier", 32, "bold"))
        if gold > high_score:
            with open("highscore.txt", "w") as f: f.write(str(gold))

    screen.update(); time.sleep(0.015)

screen.exitonclick()
