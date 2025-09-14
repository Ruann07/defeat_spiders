import pgzrun
import random
from pygame import Rect

WIDTH = 960
HEIGHT = 540
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game_over"
GRAVITY = 1500
HERO_SPEED = 250
HERO_JUMP_SPEED = -520
FLOOR_Y = 440
music_enabled = False

class AnimatedSprite:
    def __init__(self, initial_pos, frames_idle, frames_move, frame_rate=8.0):
        self.frames_idle = frames_idle[:]
        self.frames_move = frames_move[:]
        self.frame_index = 0.0
        self.frame_rate = float(frame_rate)
        self.facing_right = True
        start_image = frames_idle[0] if frames_idle else frames_move[0]
        self.actor = Actor(start_image, pos=initial_pos)
        self.is_moving = False

    def update_animation(self, dt):
        frames = self.frames_move if self.is_moving and self.frames_move else self.frames_idle
        if not frames:
            return
        self.frame_index += dt * self.frame_rate
        if self.frame_index >= len(frames):
            self.frame_index %= len(frames)
        index = int(self.frame_index)
        image_name = frames[index]
        self.actor.image = image_name

    def draw(self):
        self.actor.draw()

    @property
    def x(self):
        return self.actor.x

    @x.setter
    def x(self, value):
        self.actor.x = value

    @property
    def y(self):
        return self.actor.y

    @y.setter
    def y(self, value):
        self.actor.y = value

    @property
    def rect(self):
        w, h = self.actor.width, self.actor.height
        return Rect(int(self.actor.x - w / 2), int(self.actor.y - h / 2), w, h)


class Hero(AnimatedSprite):
    def __init__(self, pos):
        frames_idle = ["zombieparado"]
        frames_move = [
            "walk1",
            "walk2",
            "walk3",
            "walk4",
        ]
        super().__init__(pos, frames_idle, frames_move, frame_rate=10.0)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.health = 5
        self.invulnerable_timer = 0.0

    def update(self, dt, keys):
        move_left = keyboard.left
        move_right = keyboard.right
        target_vx = 0
        if move_left and not move_right:
            target_vx = -HERO_SPEED
            self.facing_right = False
        elif move_right and not move_left:
            target_vx = HERO_SPEED
            self.facing_right = True
        else:
            target_vx = 0
        accel = 3000
        self.vx += (target_vx - self.vx) * min(1, accel * dt)

        self.vy += GRAVITY * dt

        if keys.up and self.on_ground:
            self.vy = HERO_JUMP_SPEED
            self.on_ground = False
        self.actor.x += self.vx * dt
        self.actor.y += self.vy * dt

        if self.actor.y >= FLOOR_Y:
            self.actor.y = FLOOR_Y
            self.vy = 0
            self.on_ground = True

        self.is_moving = abs(self.vx) > 10

        if self.invulnerable_timer > 0:
            self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)

        self.update_animation(dt)

    def take_damage(self, amount):
        if self.invulnerable_timer > 0:
            return
        self.health -= amount
        self.invulnerable_timer = 1.0

class Enemy(AnimatedSprite):
    def __init__(self, pos, territory_left, territory_right, speed=100):
        frames_idle = ["spider"]
        frames_move = ["spider_walk1", "spider_walk2"]
        super().__init__(pos, frames_idle, frames_move, frame_rate=8.0)
        self.territory_left = territory_left
        self.territory_right = territory_right
        self.speed = speed * (1 + random.uniform(-0.15, 0.15))
        self.direction = 1 if random.choice([True, False]) else -1
        self.vx = self.speed * self.direction
        self.health = 1

    def update(self, dt):
        next_x = self.actor.x + self.vx * dt
        if next_x < self.territory_left:
            next_x = self.territory_left
            self.vx = abs(self.vx)
        elif next_x > self.territory_right:
            next_x = self.territory_right
            self.vx = -abs(self.vx)

        self.actor.x = next_x
        self.is_moving = abs(self.vx) > 1
        self.facing_right = self.vx > 0
        self.update_animation(dt)

    @property
    def rect(self):
        return super().rect

game_state = STATE_MENU
hero = None
enemies = []
score = 0

menu_buttons = []

def create_level():
    global hero, enemies, score
    hero = Hero((120, FLOOR_Y))
    enemies = []
    for i in range(4):
        left = 320 + i * 120
        right = left + 100
        ex = left + random.randint(0, right - left)
        enemy = Enemy((ex, FLOOR_Y), territory_left=left, territory_right=right, speed=100 + i * 10)
        enemies.append(enemy)
    score = 0

def make_menu_buttons():
    global menu_buttons
    menu_buttons = []

    def make_button(x, y, w, h, label, callback):
        rect = Rect(x, y, w, h)
        return {"rect": rect, "label": label, "callback": callback}

    center_x = WIDTH // 2
    btn_w = 300
    btn_h = 56
    gap = 18
    start_y = 160

    def start_callback():
        global game_state
        create_level()
        if music_enabled:
            start_background_music()
        game_state = STATE_PLAYING

    def toggle_music_callback():
        global music_enabled
        music_enabled = not music_enabled
        if music_enabled:
            start_background_music()
        else:
            stop_background_music()

    def exit_callback():
        quit()

    menu_buttons.append(make_button(center_x - btn_w // 2, start_y, btn_w, btn_h, "INICIAR JOGO", start_callback))
    menu_buttons.append(make_button(center_x - btn_w // 2, start_y + (btn_h + gap), btn_w, btn_h, "LIGAR/DESLIGAR MÚSICA", toggle_music_callback))
    menu_buttons.append(make_button(center_x - btn_w // 2, start_y + 2 * (btn_h + gap), btn_w, btn_h, "SAIR", exit_callback))

make_menu_buttons()

def start_background_music():
    music.play("let-the-games-begin")
    music.set_volume(0.6)

def stop_background_music():
    music.stop()

def draw():
    screen.clear()
    bg = Actor("background", pos=(WIDTH // 2, HEIGHT // 2))
    bg.draw()

    if game_state == STATE_MENU:
        draw_menu(screen)
        return

    if game_state == STATE_PLAYING:
        screen.draw.filled_rect(Rect(0, FLOOR_Y + 40, WIDTH, HEIGHT - FLOOR_Y - 40), (60, 40, 20))
        for enemy in enemies:
            enemy.draw()
        if hero:
            if hero.invulnerable_timer > 0 and int(hero.invulnerable_timer * 10) % 2 == 0:
                pass
            else:
                hero.draw()

        screen.draw.text(f"Vidas: {hero.health}", (16, 8), fontsize=28)
        screen.draw.text(f"Pontos: {score}", (16, 36), fontsize=28)

    if game_state == STATE_GAME_OVER:
        screen.draw.text("GAME OVER", center=(WIDTH // 2, HEIGHT // 2 - 40), fontsize=72)
        screen.draw.text("Presione Enter para retornar", center=(WIDTH // 2, HEIGHT // 2 + 40), fontsize=28)
        screen.draw.text(f"Sua Pontuação: {score}", center=(WIDTH // 2, HEIGHT // 2 + 80), fontsize=28)

def draw_menu(screen):
    screen.draw.text("DEFEAT THE SPIDERS", center=(WIDTH // 2, 80), fontsize=64)
    for btn in menu_buttons:
        r = btn["rect"]
        screen.draw.filled_rect(r, (50, 110, 60))
        screen.draw.rect(r, (200, 200, 200))
        screen.draw.text(btn["label"], center=(r.centerx, r.centery), fontsize=30)

    music_label = "Música: Ligada" if music_enabled else "Música: Desligada"
    screen.draw.text(music_label, (WIDTH - 200, 8), fontsize=20)

def update(dt):
    global music_enabled
    global game_state, score
    if game_state == STATE_PLAYING:
        hero.update(dt, keyboard)
        for enemy in enemies[:]:
            enemy.update(dt)
            if hero.rect.colliderect(enemy.rect):
                if hero.vy > 100:
                    enemies.remove(enemy)
                    score += 10
                else:
                    hero.take_damage(1)
                    if hero.health <= 0:
                        game_state = STATE_GAME_OVER
                        if music_enabled:
                            music_enabled = not music_enabled
                        stop_background_music()
        if not enemies and game_state == STATE_PLAYING:
            for i in range(4):
                left = 320 + i * 150
                right = left + 140
                ex = left + random.randint(0, max(1, right - left))
                enemy = Enemy((ex, FLOOR_Y), territory_left=left, territory_right=right, speed=120 + i * 8)
                enemies.append(enemy)

def on_mouse_down(pos):
    global game_state
    if game_state == STATE_MENU:
        for btn in menu_buttons:
            if btn["rect"].collidepoint(pos):
                callback = btn["callback"]
                callback()

def on_key_down(key):
    global game_state
    if game_state == STATE_GAME_OVER and key == keys.RETURN:
        game_state = STATE_MENU

create_level()
if not music_enabled:
    stop_background_music()
