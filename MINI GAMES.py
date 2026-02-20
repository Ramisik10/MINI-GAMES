import arcade
import random
import json
import os
import math
from enum import Enum
import time


SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
SCREEN_TITLE = "🎮 MINI GAMES 🎮"

# Игровые константы
PLAYER_SIZE = 50
CAR_WIDTH = 70
CAR_HEIGHT = 120
ROAD_LANE_WIDTH = 300
ROAD_LANES = 3
LANE_POSITIONS = []

for i in range(ROAD_LANES):
    lane_x = (i + 1) * (SCREEN_WIDTH / (ROAD_LANES + 1))
    LANE_POSITIONS.append(lane_x)

# Константы для игры Волк и яйца
WOLF_SPEED = 7
EGG_SPEED_WOLF = 4
EGG_SPAWN_RATE_WOLF = 0.5
WOLF_GAME_DURATION = 30

# Цвета (RGB)
COLORS = {
    "WHITE": (255, 255, 255),
    "BLACK": (0, 0, 0),
    "RED": (255, 50, 50),
    "GREEN": (50, 255, 50),
    "BLUE": (50, 100, 255),
    "YELLOW": (255, 255, 50),
    "PURPLE": (200, 50, 255),
    "CYAN": (50, 255, 255),
    "ORANGE": (255, 150, 50),
    "PINK": (255, 100, 200),
    "GOLD": (255, 215, 0),
    "SILVER": (192, 192, 192),
    "DARK_GRAY": (40, 40, 40),
    "ROAD_GRAY": (60, 60, 60),
    "BUTTON_BLUE": (70, 130, 230),
    "BUTTON_HOVER": (100, 160, 255),
    "MENU_BG": (0, 0, 0),
    "GRASS_GREEN": (50, 150, 50),
    "SKY_BLUE": (100, 150, 255),
    "LIGHT_RED": (255, 100, 100),
    "LIGHT_GREEN": (100, 255, 100),
    "DARK_BLUE": (30, 30, 60),
    "LIGHT_PURPLE": (180, 100, 255),
    "BRONZE": (205, 127, 50),
    "GRID_GRAY": (80, 80, 80),
    "CELL_HIDDEN": (100, 100, 100),
    "CELL_SAFE": (50, 200, 50),
    "CELL_MINE": (200, 50, 50),
    "WOLF_GRAY": (128, 128, 128),
    "EGG_WHITE": (255, 255, 240),
    "BROWN": (139, 69, 19),
}

# Состояния игры
class GameState(Enum):
    MENU = "menu"
    SELECT_GAME = "select_game"
    RACING = "racing"
    CLICKER = "clicker"
    MINES = "mines"
    MINES_GAME = "mines_game"
    WOLF_GAME = "wolf_game"
    GAME_OVER = "game_over"
    CASES = "cases"
    SKINS = "skins"
    SETTINGS = "settings"
    STATS = "stats"
    ACTION_FEEDBACK = "action_feedback"


def draw_rect_filled(x, y, width, height, color):
    arcade.draw_lrbt_rectangle_filled(
        x - width/2,
        x + width/2,
        y - height/2,
        y + height/2,
        color
    )

def draw_rect_outline(x, y, width, height, color, border_width=2):
    arcade.draw_lrbt_rectangle_outline(
        x - width/2,
        x + width/2,
        y - height/2,
        y + height/2,
        color,
        border_width
    )

def draw_circle_filled(x, y, radius, color):
    arcade.draw_circle_filled(x, y, radius, color)

def draw_triangle_filled(x, y, size, color, direction="down"):
    if direction == "down":
        points = ((x, y - size), (x - size, y + size), (x + size, y + size))
    else:
        points = ((x, y + size), (x - size, y - size), (x + size, y - size))
    arcade.draw_triangle_filled(points[0][0], points[0][1],
                               points[1][0], points[1][1],
                               points[2][0], points[2][1],
                               color)

def draw_text_with_outline(text, x, y, color, size, anchor_x="center", anchor_y="center"):
    # Черный контур
    for dx in [-2, 0, 2]:
        for dy in [-2, 0, 2]:
            if dx != 0 or dy != 0:
                arcade.draw_text(
                    text, x + dx, y + dy,
                    (0, 0, 0), size,
                    anchor_x=anchor_x, anchor_y=anchor_y,
                    bold=True
                )
    
    # Основной текст
    arcade.draw_text(
        text, x, y,
        color, size,
        anchor_x=anchor_x, anchor_y=anchor_y,
        bold=True
    )


class WolfSprite:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 60
        self.height = 60
        self.change_x = 0
        self.facing_right = True
        
    def draw(self):
        # Тело волка
        draw_rect_filled(self.x, self.y, self.width, self.height, COLORS["WOLF_GRAY"])
        
        # Голова
        draw_circle_filled(self.x, self.y + 25, 20, COLORS["WOLF_GRAY"])
        
        # Уши
        draw_triangle_filled(self.x - 12, self.y + 40, 8, COLORS["WOLF_GRAY"], "up")
        draw_triangle_filled(self.x + 12, self.y + 40, 8, COLORS["WOLF_GRAY"], "up")
        
        # Глаза
        if self.facing_right:
            draw_circle_filled(self.x + 5, self.y + 30, 4, COLORS["WHITE"])
            draw_circle_filled(self.x - 5, self.y + 30, 4, COLORS["WHITE"])
            draw_circle_filled(self.x + 5, self.y + 30, 2, COLORS["BLACK"])
            draw_circle_filled(self.x - 5, self.y + 30, 2, COLORS["BLACK"])
        else:
            draw_circle_filled(self.x + 5, self.y + 30, 4, COLORS["WHITE"])
            draw_circle_filled(self.x - 5, self.y + 30, 4, COLORS["WHITE"])
            draw_circle_filled(self.x + 5, self.y + 30, 2, COLORS["BLACK"])
            draw_circle_filled(self.x - 5, self.y + 30, 2, COLORS["BLACK"])
        
        # Нос
        draw_circle_filled(self.x, self.y + 20, 5, COLORS["BLACK"])
        
        # Пасть
        if self.facing_right:
            draw_rect_filled(self.x + 8, self.y + 15, 8, 3, COLORS["RED"])
        else:
            draw_rect_filled(self.x - 8, self.y + 15, 8, 3, COLORS["RED"])
        
    def update(self):
        self.x += self.change_x
        # Ограничение по краям экрана
        if self.x < self.width // 2:
            self.x = self.width // 2
        if self.x > SCREEN_WIDTH - self.width // 2:
            self.x = SCREEN_WIDTH - self.width // 2
            
        # Обновление направления
        if self.change_x > 0:
            self.facing_right = True
        elif self.change_x < 0:
            self.facing_right = False

class EggSprite:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 40
        self.broken = False
        self.speed = EGG_SPEED_WOLF
        
    def draw(self):
        if not self.broken:
            # Целое яйцо
            draw_rect_filled(self.x, self.y, self.width, self.height, COLORS["EGG_WHITE"])
            draw_circle_filled(self.x, self.y + 15, 8, COLORS["EGG_WHITE"])
            draw_circle_filled(self.x, self.y - 15, 8, COLORS["EGG_WHITE"])
        else:
            # Разбитое яйцо
            draw_rect_filled(self.x - 5, self.y - 5, 15, 15, COLORS["YELLOW"])
            draw_rect_filled(self.x + 5, self.y + 5, 15, 15, COLORS["YELLOW"])
            
    def update(self):
        if not self.broken:
            self.y -= self.speed
            
    def is_off_screen(self):
        return self.y < -self.height
        
    def check_collision(self, wolf):
        if self.broken:
            return False
        return (abs(self.x - wolf.x) < (self.width // 2 + wolf.width // 2) and
                abs(self.y - wolf.y) < (self.height // 2 + wolf.height // 2))


class Player:
    def __init__(self):
        self.lane = 1
        self.x = LANE_POSITIONS[self.lane]
        self.y = 150
        self.size = PLAYER_SIZE
        self.skin_name = "Синий автомобиль"
        self.skin_color = COLORS["BLUE"]
        self.skin_shape = "car"
        self.sprite = None
        
    def set_skin(self, skin):
        """Установить скин-спрайт"""
        self.skin_name = skin.name
        self.skin_shape = skin.shape
        self.skin_color = skin.color
        
        # Если у скина есть текстура, используем спрайт
        if hasattr(skin, 'texture') and skin.texture:
            self.sprite = arcade.Sprite(
                texture=skin.texture,
                scale=self.size / 64,
                center_x=self.x,
                center_y=self.y
            )
        else:
            self.sprite = None
            self.skin_color = skin.color
        
    def move_left(self):
        if self.lane > 0:
            self.lane -= 1
            self.x = LANE_POSITIONS[self.lane]
            if self.sprite:
                self.sprite.center_x = self.x
            
    def move_right(self):
        if self.lane < ROAD_LANES - 1:
            self.lane += 1
            self.x = LANE_POSITIONS[self.lane]
            if self.sprite:
                self.sprite.center_x = self.x
                
    def draw(self):
        if self.sprite:
            self.sprite.draw()
        else:
            # Резервная отрисовка цветными фигурами
            if self.skin_shape == "car":
                draw_rect_filled(self.x, self.y, self.size, self.size, self.skin_color)
                draw_rect_filled(self.x, self.y + 10, self.size - 10, 15, COLORS["BLACK"])
                draw_circle_filled(self.x - 15, self.y - 15, 8, COLORS["BLACK"])
                draw_circle_filled(self.x + 15, self.y - 15, 8, COLORS["BLACK"])
                
            elif self.skin_shape == "monster":
                draw_circle_filled(self.x, self.y, self.size/2, self.skin_color)
                draw_circle_filled(self.x - 10, self.y + 5, 6, COLORS["WHITE"])
                draw_circle_filled(self.x + 10, self.y + 5, 6, COLORS["WHITE"])
                draw_circle_filled(self.x - 10, self.y + 5, 3, COLORS["BLACK"])
                draw_circle_filled(self.x + 10, self.y + 5, 3, COLORS["BLACK"])
                draw_triangle_filled(self.x, self.y - 10, 15, COLORS["RED"])
                
            elif self.skin_shape == "alien":
                draw_rect_filled(self.x, self.y, self.size, self.size, self.skin_color)
                draw_circle_filled(self.x, self.y + 15, 8, COLORS["BLACK"])
                draw_circle_filled(self.x - 12, self.y, 6, COLORS["GREEN"])
                draw_circle_filled(self.x + 12, self.y, 6, COLORS["GREEN"])
                
            elif self.skin_shape == "robot":
                draw_rect_filled(self.x, self.y, self.size, self.size, self.skin_color)
                draw_rect_filled(self.x, self.y + 10, self.size - 20, 10, COLORS["SILVER"])
                draw_circle_filled(self.x - 10, self.y - 10, 5, COLORS["RED"])
                draw_circle_filled(self.x + 10, self.y - 10, 5, COLORS["GREEN"])

class Car:
    def __init__(self, lane=None):
        self.width = CAR_WIDTH
        self.height = CAR_HEIGHT
        
        if lane is None:
            self.lane = random.randint(0, ROAD_LANES - 1)
        else:
            self.lane = lane
            
        self.x = LANE_POSITIONS[self.lane]
        self.y = SCREEN_HEIGHT + self.height
        
        self.speed = 7.0 + random.uniform(-1, 1)
        
        car_types = [
            {"color": COLORS["RED"], "name": "Спорткар"},
            {"color": COLORS["BLUE"], "name": "Седан"},
            {"color": COLORS["GREEN"], "name": "Внедорожник"},
            {"color": COLORS["YELLOW"], "name": "Такси"},
            {"color": COLORS["PURPLE"], "name": "Лимузин"},
            {"color": COLORS["ORANGE"], "name": "Грузовик"},
        ]
        
        car_type = random.choice(car_types)
        self.color = car_type["color"]
        self.name = car_type["name"]
        
    def update(self, level_multiplier=1.0):
        self.y -= self.speed * level_multiplier
        return self.y < -self.height
        
    def draw(self):
        draw_rect_filled(self.x, self.y, self.width, self.height, self.color)
        draw_rect_filled(self.x, self.y + 25, self.width - 25, 40, COLORS["BLACK"])
        draw_rect_filled(self.x - 30, self.y - 45, 15, 20, COLORS["YELLOW"])
        draw_rect_filled(self.x + 30, self.y - 45, 15, 20, COLORS["YELLOW"])
        draw_circle_filled(self.x - 25, self.y - 40, 12, COLORS["BLACK"])
        draw_circle_filled(self.x + 25, self.y - 40, 12, COLORS["BLACK"])

class ClickerCircle:
    def __init__(self):
        self.radius = random.randint(30, 40)
        self.x = random.randint(self.radius + 50, SCREEN_WIDTH - self.radius - 50)
        self.y = random.randint(self.radius + 150, SCREEN_HEIGHT - self.radius - 150)
        self.color = COLORS["YELLOW"]
        self.spawn_time = time.time()
        self.lifetime = 1.2
        self.clicked = False
        
    def is_alive(self):
        return (time.time() - self.spawn_time < self.lifetime) and not self.clicked
        
    def is_clicked(self, x, y):
        distance = math.sqrt((x - self.x)**2 + (y - self.y)**2)
        return distance <= self.radius
        
    def draw(self):
        if self.is_alive():
            # Рисуем круг с эффектом пульсации
            time_left = self.lifetime - (time.time() - self.spawn_time)
            scale = 1.0 + math.sin(time.time() * 10) * 0.05
            
            draw_circle_filled(self.x, self.y, self.radius * scale, self.color)
            arcade.draw_circle_outline(self.x, self.y, self.radius * scale, COLORS["WHITE"], 3)
            
            # Текст внутри кружка
            draw_text_with_outline("+1", self.x, self.y, COLORS["BLACK"], 20)
            
            if time_left < 0.3:
                alpha = int(255 * (time_left / 0.3))
                arcade.draw_circle_outline(self.x, self.y, self.radius * scale + 10, 
                                  (255, 255, 255, alpha), 3)

class MinesGame:
    def __init__(self, bet_amount):
        self.bet_amount = bet_amount
        self.grid_size = 9
        self.cell_size = 50
        # Смещаем сетку выше, чтобы кнопки не перекрывали поле
        self.grid_offset_x = (SCREEN_WIDTH - self.grid_size * self.cell_size) // 2
        self.grid_offset_y = (SCREEN_HEIGHT - self.grid_size * self.cell_size) // 2 - 30
        self.mines_count = self.grid_size * self.grid_size // 2
        self.current_win = bet_amount
        self.grid = []
        self.revealed = []
        self.game_over = False
        self.won = False
        self.init_grid()
        
    def init_grid(self):
        self.grid = [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        self.revealed = [[False for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        
        mines_positions = random.sample(
            [(r, c) for r in range(self.grid_size) for c in range(self.grid_size)],
            self.mines_count
        )
        
        for r, c in mines_positions:
            self.grid[r][c] = -1
            
    def click_cell(self, row, col):
        if self.game_over or self.revealed[row][col]:
            return
            
        self.revealed[row][col] = True
        
        if self.grid[row][col] == -1:
            self.game_over = True
            self.won = False
            return
            
        self.current_win += int(self.bet_amount * 0.1)
        
        all_revealed = all(
            self.revealed[r][c] or self.grid[r][c] == -1
            for r in range(self.grid_size)
            for c in range(self.grid_size)
        )
        
        if all_revealed:
            self.game_over = True
            self.won = True
            
    def get_cell_at_pos(self, x, y):
        col = int((x - self.grid_offset_x) // self.cell_size)
        row = int((y - self.grid_offset_y) // self.cell_size)
        
        if 0 <= row < self.grid_size and 0 <= col < self.grid_size:
            return row, col
        return None, None
        
    def draw(self):
        # Заголовок игры - смещаем выше
        draw_text_with_outline("💣 ИГРА МИНЫ", 
                             SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50,
                             COLORS["CYAN"], 36)
        
        # Информация о ставке
        draw_text_with_outline(f"💰 СТАВКА: {self.bet_amount} монет",
                             SCREEN_WIDTH // 2, SCREEN_HEIGHT - 90,
                             COLORS["GOLD"], 24)
        
        draw_text_with_outline(f"🎯 ВЫИГРЫШ: {self.current_win} монет",
                             SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120,
                             COLORS["GREEN"] if not self.game_over else COLORS["RED"], 28)
        
        # Рисуем сетку
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                x = self.grid_offset_x + col * self.cell_size + self.cell_size // 2
                y = self.grid_offset_y + row * self.cell_size + self.cell_size // 2
                
                if self.revealed[row][col]:
                    if self.grid[row][col] == -1:
                        color = COLORS["CELL_MINE"]
                        text = "💣"
                    else:
                        color = COLORS["CELL_SAFE"]
                        text = "💰"
                else:
                    color = COLORS["CELL_HIDDEN"]
                    text = "❓"
                
                draw_rect_filled(x, y, self.cell_size - 2, self.cell_size - 2, color)
                draw_rect_outline(x, y, self.cell_size - 2, self.cell_size - 2, COLORS["WHITE"], 1)
                
                draw_text_with_outline(text, x, y, COLORS["WHITE"], 20)

class WolfGame:
    def __init__(self):
        self.wolf = WolfSprite(SCREEN_WIDTH // 2, 100)
        self.eggs = []
        self.score = 0
        self.time_remaining = WOLF_GAME_DURATION
        self.game_active = True
        self.last_spawn_time = time.time()
        self.start_time = time.time()
        
    def update(self, delta_time):
        if not self.game_active:
            return
            
        # Обновление времени
        self.time_remaining = max(0, WOLF_GAME_DURATION - (time.time() - self.start_time))
        if self.time_remaining <= 0:
            self.game_active = False
            return
            
        # Спавн яиц
        if time.time() - self.last_spawn_time > EGG_SPAWN_RATE_WOLF:
            self.spawn_egg()
            self.last_spawn_time = time.time()
            
        # Обновление волка
        self.wolf.update()
        
        # Обновление яиц и проверка коллизий
        for egg in self.eggs[:]:
            egg.update()
            
            # Проверка столкновения с волком
            if egg.check_collision(self.wolf) and not egg.broken:
                egg.broken = True
                self.score += 1
                
            # Удаление упавших яиц
            if egg.is_off_screen():
                self.eggs.remove(egg)
                
    def spawn_egg(self):
        x = random.randint(50, SCREEN_WIDTH - 50)
        self.eggs.append(EggSprite(x, SCREEN_HEIGHT - 50))
        
    def draw(self):
        # Фон
        arcade.set_background_color(COLORS["SKY_BLUE"])
        
        # Трава внизу
        draw_rect_filled(SCREEN_WIDTH // 2, 50, SCREEN_WIDTH, 100, COLORS["GRASS_GREEN"])
        
        # Рисуем волка и яйца
        self.wolf.draw()
        for egg in self.eggs:
            egg.draw()
            
        # Информация
        draw_text_with_outline(f"🐺 СЧЕТ: {self.score}", 
                             150, SCREEN_HEIGHT - 50,
                             COLORS["WHITE"], 32, anchor_x="left")
        
        draw_text_with_outline(f"⏰ {self.time_remaining:.1f}с", 
                             SCREEN_WIDTH - 150, SCREEN_HEIGHT - 50,
                             COLORS["YELLOW"], 32, anchor_x="right")
        
    def on_key_press(self, key):
        if key in (arcade.key.LEFT, arcade.key.A):
            self.wolf.change_x = -WOLF_SPEED
            self.wolf.facing_right = False
        elif key in (arcade.key.RIGHT, arcade.key.D):
            self.wolf.change_x = WOLF_SPEED
            self.wolf.facing_right = True
            
    def on_key_release(self, key):
        if key in (arcade.key.LEFT, arcade.key.RIGHT, arcade.key.A, arcade.key.D):
            self.wolf.change_x = 0

class Button:
    def __init__(self, x, y, width, height, text, action=None, color=None, hover_color=None, text_size=20):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.action = action
        self.color = color or COLORS["BUTTON_BLUE"]
        self.hover_color = hover_color or COLORS["BUTTON_HOVER"]
        self.hovered = False
        self.text_size = text_size
        self.visible = True
        
    def check_hover(self, mouse_x, mouse_y):
        if not self.visible:
            return False
            
        left = self.x - self.width // 2
        right = self.x + self.width // 2
        top = self.y + self.height // 2
        bottom = self.y - self.height // 2
        
        self.hovered = (left <= mouse_x <= right and bottom <= mouse_y <= top)
        return self.hovered
        
    def draw(self):
        if not self.visible:
            return
            
        color = self.hover_color if self.hovered else self.color
        
        # Рисуем кнопку с тенью
        if self.hovered:
            draw_rect_filled(self.x, self.y - 3, self.width + 4, self.height + 4, (0, 0, 0, 100))
        
        draw_rect_filled(self.x, self.y, self.width, self.height, color)
        draw_rect_outline(self.x, self.y, self.width, self.height, COLORS["WHITE"], 2)
        
        # Разбиваем текст на строки если нужно
        lines = self.text.split('\n')
        for i, line in enumerate(lines):
            y_offset = (len(lines) - 1) * 10 - i * 20
            draw_text_with_outline(line, self.x, self.y + y_offset, 
                                 COLORS["WHITE"], self.text_size)

class Skin:
    def __init__(self, name, color, price, texture_path=None, shape="car", rarity="common", description=""):
        self.name = name
        self.color = color
        self.price = price
        self.texture_path = texture_path
        self.texture = None
        self.shape = shape
        self.rarity = rarity
        self.description = description
        self.unlocked = (price == 0)
        
    def load_texture(self):
        if self.texture_path and os.path.exists(self.texture_path):
            try:
                self.texture = arcade.load_texture(self.texture_path)
            except:
                self.texture = None
        return self.texture

class Case:
    def __init__(self, name, price, possible_skins):
        self.name = name
        self.price = price
        self.possible_skins = possible_skins
        
    def open(self):
        return random.choice(self.possible_skins)


class MiniGames(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        
        self.game_state = GameState.MENU
        self.player = None
        self.cars = []
        self.clicker_circles = []
        self.buttons = []
        self.cases = []
        self.skins = []
        self.mines_game = None
        self.wolf_game = None
        
        # Игровые переменные
        self.score = 0
        self.total_coins = 1000
        self.high_score = 0
        self.current_level = 1
        self.cars_dodged = 0
        
        self.clicker_time = 15
        self.clicker_score = 0
        self.clicker_active = False
        
        self.car_spawn_timer = 0
        self.clicker_spawn_timer = 0
        
        # Переменные для обратной связи
        self.feedback_text = ""
        self.feedback_timer = 0
        self.feedback_color = COLORS["WHITE"]
        
        self.sound_enabled = True
        
        # Звуки
        self.menu_music = None
        self.click_sound = None
        self.coin_sound = None
        self.game_over_sound = None
        self.explosion_sound = None
        self.wolf_sound = None
        
        # Загрузка данных и звуков
        self.load_data()
        self.load_sounds()
        self.init_skins()
        self.init_cases()
        self.setup_menu()
        
        arcade.set_background_color(COLORS["MENU_BG"])
        
    def load_sounds(self):
        try:
            # Загружаем встроенные звуки из библиотеки arcade
            self.click_sound = arcade.load_sound(":resources:sounds/coin1.wav")
            self.coin_sound = arcade.load_sound(":resources:sounds/coin2.wav")
            self.game_over_sound = arcade.load_sound(":resources:sounds/gameover1.wav")
            self.explosion_sound = arcade.load_sound(":resources:sounds/explosion1.wav")
            self.wolf_sound = arcade.load_sound(":resources:sounds/hurt1.wav")
            
            # Фоновая музыка (используем встроенный звук как мелодию)
            self.menu_music = arcade.load_sound(":resources:sounds/upgrade1.wav")
        except Exception as e:
            print(f"⚠️ Ошибка загрузки звуков: {e}")
            self.sound_enabled = False
            
    def play_sound(self, sound):
        # Воспроизведение звука если включен
        if self.sound_enabled and sound:
            arcade.play_sound(sound)
        
    def show_feedback(self, text, color=COLORS["GOLD"], duration=1.0):
        self.feedback_text = text
        self.feedback_color = color
        self.feedback_timer = int(duration * 60)
        self.play_sound(self.click_sound)
        
    def load_data(self):
        self._loaded_data = {"unlocked_skins": [], "active_skin": "Синий автомобиль"}
        
        try:
            if os.path.exists("mini_games_save.json"):
                with open("mini_games_save.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                    
                    self.total_coins = data.get("coins", 1000)
                    self.high_score = data.get("high_score", 0)
                    
                    unlocked_skins = data.get("unlocked_skins", [])
                    active_skin_name = data.get("active_skin", "Синий автомобиль")
                    
                    self._loaded_data = {
                        "unlocked_skins": unlocked_skins,
                        "active_skin": active_skin_name
                    }
        except:
            self.total_coins = 1000
            self.high_score = 0
            
    def save_data(self):
        try:
            data = {
                "coins": self.total_coins,
                "high_score": self.high_score,
                "unlocked_skins": [skin.name for skin in self.skins if skin.unlocked],
                "active_skin": self._loaded_data.get("active_skin", "Синий автомобиль")
            }
            
            with open("mini_games_save.json", "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
            self.play_sound(self.coin_sound)
        except:
            pass
            
    def init_skins(self):
        self.skins = [
            # Common skins
            Skin("🚗 Синий автомобиль", COLORS["BLUE"], 0, None, "car", "common", "Базовый автомобиль"),
            Skin("🏎️ Красный спорткар", COLORS["RED"], 200, None, "car", "common", "Быстрый спорткар"),
            Skin("🚙 Зеленый внедорожник", COLORS["GREEN"], 200, None, "car", "common", "Большой внедорожник"),
            Skin("🚕 Желтое такси", COLORS["YELLOW"], 200, None, "car", "common", "Городское такси"),
            Skin("🚌 Фиолетовый лимузин", COLORS["PURPLE"], 300, None, "car", "common", "Роскошный лимузин"),
            
            # Monster skins
            Skin("👾 Красный монстр", COLORS["RED"], 500, None, "monster", "rare", "Злой красный монстр"),
            Skin("👾 Зеленый монстр", COLORS["GREEN"], 500, None, "monster", "rare", "Слизкий зеленый монстр"),
            Skin("👾 Синий монстр", COLORS["BLUE"], 500, None, "monster", "rare", "Холодный синий монстр"),
            
            # Legendary skins
            Skin("🐉 Космический дракон", COLORS["CYAN"], 2000, None, "dragon", "legendary", "Дракон из космоса"),
            Skin("⚡ Черный ниндзя", COLORS["BLACK"], 2500, None, "ninja", "legendary", "Боевая черепаха-ниндзя"),
        ]
        
        # Загружаем разблокированные скины
        for skin in self.skins:
            if skin.name in self._loaded_data.get("unlocked_skins", []):
                skin.unlocked = True
                    
    def init_cases(self):
        common_skins = [s for s in self.skins if s.rarity == "common" and s.price > 0]
        rare_skins = [s for s in self.skins if s.rarity == "rare"]
        legendary_skins = [s for s in self.skins if s.rarity == "legendary"]
        
        self.cases = [
            Case("📦 Обычный кейс", 100, common_skins),
            Case("📦 Редкий кейс", 500, rare_skins),
            Case("📦 Легендарный кейс", 2000, legendary_skins),
        ]
        
    def clear_buttons(self):
        self.buttons = []
        
    def setup_menu(self):
        self.clear_buttons()
        
        self.buttons = [
            Button(SCREEN_WIDTH // 2, 520, 300, 70, "🎮 ИГРАТЬ", self.open_select_game, text_size=28),
            Button(SCREEN_WIDTH // 2, 430, 300, 70, "🎨 СКИНЫ", self.open_skins, text_size=28),
            Button(SCREEN_WIDTH // 2, 340, 300, 70, "📦 КЕЙСЫ", self.open_cases, text_size=28),
            Button(SCREEN_WIDTH // 2, 250, 300, 70, "⚙️ НАСТРОЙКИ", self.open_settings, text_size=28),
            Button(SCREEN_WIDTH // 2, 160, 300, 70, "🏆 СТАТИСТИКА", self.open_stats, text_size=28),
        ]
        
    def open_select_game(self):
        self.show_feedback("⚡ ВЫБЕРИ РЕЖИМ ⚡", COLORS["CYAN"])
        self.clear_buttons()
        
        self.buttons = [
            Button(SCREEN_WIDTH // 2, 540, 300, 70, "🏁 ГОНКИ", 
                  self.start_racing_game, text_size=28),
            Button(SCREEN_WIDTH // 2, 440, 300, 70, "🎯 КЛИКЕР", 
                  self.start_clicker_game, text_size=28),
            Button(SCREEN_WIDTH // 2, 340, 300, 70, "💣 МИНЫ", 
                  self.start_mines_game, text_size=28),
            Button(SCREEN_WIDTH // 2, 240, 300, 70, "🐺 ВОЛК И ЯЙЦА", 
                  self.start_wolf_game, text_size=28),
            Button(SCREEN_WIDTH // 2, 140, 200, 50, "НАЗАД", self.return_to_menu, text_size=22),
        ]
        
        self.game_state = GameState.SELECT_GAME
        
    def start_racing_game(self):
        self.show_feedback("🏁 ГОНКИ НАЧАЛИСЬ! 🏁", COLORS["GREEN"])
        self.clear_buttons()
        self.player = Player()
        
        active_name = self._loaded_data.get("active_skin", "Синий автомобиль")
        for skin in self.skins:
            if skin.name == active_name and skin.unlocked:
                self.player.set_skin(skin)
                break
        
        self.cars = []
        self.score = 0
        self.cars_dodged = 0
        self.current_level = 1
        self.car_spawn_timer = 0
        
        self.game_state = GameState.RACING
        
    def start_clicker_game(self):
        self.show_feedback("🎯 ЖМИ НА КРУЖКИ! 🎯", COLORS["YELLOW"])
        self.clear_buttons()
        self.clicker_circles = []
        self.clicker_time = 15
        self.clicker_score = 0
        self.clicker_active = True
        self.clicker_spawn_timer = 0
        
        self.buttons.append(
            Button(SCREEN_WIDTH // 2, 60, 150, 40, "В МЕНЮ", self.return_to_menu, text_size=18)
        )
        
        self.game_state = GameState.CLICKER
        
    def start_mines_game(self):
        self.show_feedback("💣 ВЫБЕРИ СТАВКУ 💣", COLORS["PURPLE"])
        self.clear_buttons()
        
        self.buttons = [
            Button(SCREEN_WIDTH // 2, 500, 200, 70, "💰 10", lambda: self.start_mines_with_bet(10), text_size=24),
            Button(SCREEN_WIDTH // 2, 400, 200, 70, "💰 50", lambda: self.start_mines_with_bet(50), text_size=24),
            Button(SCREEN_WIDTH // 2, 300, 200, 70, "💰 100", lambda: self.start_mines_with_bet(100), text_size=24),
            Button(SCREEN_WIDTH // 2, 200, 200, 70, "💰 500", lambda: self.start_mines_with_bet(500), text_size=24),
            Button(SCREEN_WIDTH // 2, 100, 150, 40, "НАЗАД", self.return_to_menu, text_size=18),
        ]
        
        self.game_state = GameState.MINES
        
    def start_mines_with_bet(self, bet_amount):
        if self.total_coins >= bet_amount:
            self.total_coins -= bet_amount
            self.mines_game = MinesGame(bet_amount)
            
            self.clear_buttons()
            # Кнопки размещаем ниже, чтобы не перекрывали поле
            self.buttons = [
                Button(SCREEN_WIDTH // 2 - 100, 80, 140, 40, "ЗАБРАТЬ", self.collect_mines_prize, text_size=16),
                Button(SCREEN_WIDTH // 2 + 100, 80, 140, 40, "В МЕНЮ", self.return_to_menu, text_size=16),
            ]
            
            self.show_feedback(f"💰 СТАВКА: {bet_amount} 💰", COLORS["GOLD"])
            self.game_state = GameState.MINES_GAME
        else:
            self.show_feedback(f"❌ НУЖНО {bet_amount} МОНЕТ ❌", COLORS["RED"])
            
    def start_wolf_game(self):
        self.show_feedback("🐺 ВОЛК ЛОВИТ ЯЙЦА! 🐺", COLORS["BROWN"])
        self.clear_buttons()
        self.wolf_game = WolfGame()
        
        # Кнопка для выхода в меню
        self.buttons = [
            Button(SCREEN_WIDTH // 2, 60, 150, 40, "В МЕНЮ", self.return_to_menu, text_size=18),
        ]
        
        self.game_state = GameState.WOLF_GAME
            
    def collect_mines_prize(self):
        if self.mines_game and not self.mines_game.game_over:
            self.total_coins += self.mines_game.current_win
            self.show_feedback(f"🎉 ВЫИГРЫШ: {self.mines_game.current_win} 🎉", COLORS["GREEN"])
            self.play_sound(self.coin_sound)
            self.save_data()
            self.return_to_menu()
        else:
            self.return_to_menu()
            
    def open_cases(self):
        self.show_feedback("📦 ОТКРОЙ КЕЙС 📦", COLORS["CYAN"])
        self.clear_buttons()
        
        for i, case in enumerate(self.cases):
            x = SCREEN_WIDTH // 2
            y = 500 - i * 120
            
            self.buttons.append(
                Button(x, y, 300, 80, f"{case.name}\n{case.price} монет", 
                      lambda c=case: self.open_case(c), text_size=16)
            )
        
        self.buttons.append(
            Button(SCREEN_WIDTH // 2, 80, 150, 40, "НАЗАД", self.return_to_menu, text_size=18)
        )
        
        self.game_state = GameState.CASES
        
    def open_skins(self):
        self.show_feedback("🎨 ВЫБЕРИ СКИН 🎨", COLORS["PURPLE"])
        self.clear_buttons()
        
        skin_index = 0
        for row in range(3):
            for col in range(4):
                if skin_index < len(self.skins):
                    skin = self.skins[skin_index]
                    
                    x = 150 + col * 200
                    y = 550 - row * 130
                    
                    if skin.unlocked:
                        if self._loaded_data.get("active_skin") == skin.name:
                            button_text = f"{skin.name}\n✓ АКТИВЕН"
                        else:
                            button_text = f"{skin.name}"
                    else:
                        button_text = f"{skin.name}\n{skin.price} монет"
                    
                    if skin.rarity == "common":
                        color = COLORS["BLUE"]
                    elif skin.rarity == "rare":
                        color = COLORS["PURPLE"]
                    else:
                        color = COLORS["GOLD"]
                    
                    self.buttons.append(
                        Button(x, y, 170, 90, button_text,
                              lambda s=skin: self.select_skin(s),
                              color=color, text_size=12)
                    )
                    
                    skin_index += 1
        
        self.buttons.append(
            Button(SCREEN_WIDTH // 2, 70, 150, 40, "НАЗАД", self.return_to_menu, text_size=18)
        )
        
        self.game_state = GameState.SKINS
        
    def open_settings(self):
        self.show_feedback("⚙️ НАСТРОЙКИ ⚙️", COLORS["SILVER"])
        self.clear_buttons()
        
        sound_text = "🔊 ЗВУК ВКЛ" if self.sound_enabled else "🔇 ЗВУК ВЫКЛ"
        self.buttons = [
            Button(SCREEN_WIDTH // 2, 450, 300, 70, sound_text, self.toggle_sound, text_size=24),
            Button(SCREEN_WIDTH // 2, 340, 300, 70, "💾 СОХРАНИТЬ", self.save_data, text_size=24),
            Button(SCREEN_WIDTH // 2, 230, 300, 70, "🗑️ СБРОС", self.reset_progress, text_size=24),
            Button(SCREEN_WIDTH // 2, 120, 150, 40, "НАЗАД", self.return_to_menu, text_size=18),
        ]
        
        self.game_state = GameState.SETTINGS
        
    def open_stats(self):
        self.show_feedback("🏆 СТАТИСТИКА 🏆", COLORS["GOLD"])
        self.clear_buttons()
        
        self.buttons.append(
            Button(SCREEN_WIDTH // 2, 80, 150, 40, "НАЗАД", self.return_to_menu, text_size=18)
        )
        
        self.game_state = GameState.STATS
        
    def select_skin(self, skin):
        if skin.unlocked:
            self._loaded_data["active_skin"] = skin.name
            if self.player:
                self.player.set_skin(skin)
            self.show_feedback(f"✅ {skin.name} ВЫБРАН ✅", COLORS["GREEN"])
            self.play_sound(self.click_sound)
            self.save_data()
        elif self.total_coins >= skin.price:
            self.total_coins -= skin.price
            skin.unlocked = True
            self._loaded_data["active_skin"] = skin.name
            if self.player:
                self.player.set_skin(skin)
            self.show_feedback(f"🎉 КУПЛЕН: {skin.name} 🎉", COLORS["GOLD"])
            self.play_sound(self.coin_sound)
            self.save_data()
        else:
            self.show_feedback(f"❌ НУЖНО {skin.price} МОНЕТ ❌", COLORS["RED"])
            
    def open_case(self, case):
        if self.total_coins >= case.price:
            self.total_coins -= case.price
            reward = case.open()
            
            if reward.unlocked:
                compensation = case.price // 2
                self.total_coins += compensation
                self.show_feedback(f"🔄 ПОВТОР +{compensation} МОНЕТ 🔄", COLORS["SILVER"])
                self.play_sound(self.click_sound)
            else:
                reward.unlocked = True
                self._loaded_data["active_skin"] = reward.name
                if self.player:
                    self.player.set_skin(reward)
                self.show_feedback(f"🎁 НОВЫЙ СКИН: {reward.name} 🎁", COLORS["PURPLE"])
                self.play_sound(self.coin_sound)
            
            self.save_data()
        else:
            self.show_feedback(f"❌ НУЖНО {case.price} МОНЕТ ❌", COLORS["RED"])
            
    def toggle_sound(self):
        self.sound_enabled = not self.sound_enabled
        status = "ВКЛЮЧЕН" if self.sound_enabled else "ВЫКЛЮЧЕН"
        self.show_feedback(f"🔊 ЗВУК {status} 🔊", COLORS["CYAN"])
        if self.sound_enabled:
            self.play_sound(self.click_sound)
        
    def reset_progress(self):
        try:
            if os.path.exists("mini_games_save.json"):
                os.remove("mini_games_save.json")
            self.total_coins = 1000
            self.high_score = 0
            self.init_skins()
            self._loaded_data = {"unlocked_skins": [], "active_skin": "🚗 Синий автомобиль"}
            self.show_feedback("🗑️ ПРОГРЕСС СБРОШЕН 🗑️", COLORS["RED"])
            self.play_sound(self.explosion_sound)
        except Exception as e:
            self.show_feedback(f"❌ ОШИБКА: {e} ❌", COLORS["RED"])
            
    def return_to_menu(self):
        self.setup_menu()
        self.game_state = GameState.MENU
        self.clicker_active = False
        self.mines_game = None
        self.wolf_game = None
        self.show_feedback("🏠 ГЛАВНОЕ МЕНЮ 🏠", COLORS["CYAN"])
        
    def end_racing_game(self):
        coins_earned = (self.score // 100) * 2
        self.total_coins += coins_earned
        
        if self.score > self.high_score:
            self.high_score = self.score
            self.show_feedback(f"🏆 НОВЫЙ РЕКОРД: {self.score} 🏆", COLORS["GOLD"])
        else:
            self.show_feedback(f"🎮 СЧЕТ: {self.score} +{coins_earned} 🎮", COLORS["GREEN"])
        
        self.play_sound(self.game_over_sound)
        self.save_data()
        self.setup_game_over_screen()
        
    def setup_game_over_screen(self):
        self.clear_buttons()
        
        self.buttons = [
            Button(SCREEN_WIDTH // 2, 300, 200, 60, "🔄 ЕЩЕ РАЗ", self.start_racing_game, text_size=22),
            Button(SCREEN_WIDTH // 2, 200, 200, 60, "🏠 В МЕНЮ", self.return_to_menu, text_size=22),
        ]
        
        self.game_state = GameState.GAME_OVER
        
    def end_clicker_game(self):
        coins_earned = self.clicker_score
        self.total_coins += coins_earned
        
        self.show_feedback(f"⏰ ВРЕМЯ ВЫШЛО +{coins_earned} ⏰", COLORS["YELLOW"])
        self.play_sound(self.game_over_sound)
        self.save_data()
        self.clicker_active = False
        self.setup_clicker_game_over()
        
    def end_wolf_game(self):
        if self.wolf_game:
            coins_earned = self.wolf_game.score * 5
            self.total_coins += coins_earned
            
            self.show_feedback(f"🐺 СЧЕТ: {self.wolf_game.score} +{coins_earned} 🐺", COLORS["BROWN"])
            self.play_sound(self.wolf_sound)
            self.save_data()
        
        self.wolf_game = None
        self.setup_wolf_game_over()
        
    def setup_wolf_game_over(self):
        self.clear_buttons()
        
        self.buttons = [
            Button(SCREEN_WIDTH // 2, 300, 200, 60, "🔄 ЕЩЕ РАЗ", self.start_wolf_game, text_size=22),
            Button(SCREEN_WIDTH // 2, 200, 200, 60, "🏠 В МЕНЮ", self.return_to_menu, text_size=22),
        ]
        
        self.game_state = GameState.GAME_OVER
        
    def setup_clicker_game_over(self):
        self.clear_buttons()
        
        self.buttons = [
            Button(SCREEN_WIDTH // 2, 300, 200, 60, "🔄 ЕЩЕ РАЗ", self.start_clicker_game, text_size=22),
            Button(SCREEN_WIDTH // 2, 200, 200, 60, "🏠 В МЕНЮ", self.return_to_menu, text_size=22),
        ]
        
        self.game_state = GameState.GAME_OVER
        
    def end_mines_game(self):
        if self.mines_game and self.mines_game.won:
            self.total_coins += self.mines_game.current_win
            self.show_feedback(f"🎉 ПОБЕДА +{self.mines_game.current_win} 🎉", COLORS["GREEN"])
            self.play_sound(self.coin_sound)
        else:
            self.show_feedback("💥 ПОРАЖЕНИЕ 💥", COLORS["RED"])
            self.play_sound(self.explosion_sound)
        
        self.save_data()
        self.return_to_menu()
        
    def on_draw(self):
        self.clear()
        
        if self.game_state == GameState.MENU:
            self.draw_menu()
        elif self.game_state == GameState.SELECT_GAME:
            self.draw_select_game()
        elif self.game_state == GameState.RACING:
            self.draw_racing_game()
        elif self.game_state == GameState.CLICKER:
            self.draw_clicker_game()
        elif self.game_state == GameState.MINES:
            self.draw_mines_selection()
        elif self.game_state == GameState.MINES_GAME:
            self.draw_mines_game()
        elif self.game_state == GameState.WOLF_GAME:
            self.draw_wolf_game()
        elif self.game_state == GameState.GAME_OVER:
            self.draw_game_over()
        elif self.game_state == GameState.CASES:
            self.draw_cases()
        elif self.game_state == GameState.SKINS:
            self.draw_skins()
        elif self.game_state == GameState.SETTINGS:
            self.draw_settings()
        elif self.game_state == GameState.STATS:
            self.draw_stats()
            
        # Рисуем кнопки
        for button in self.buttons:
            button.draw()
            
        # Рисуем всплывающее сообщение
        if self.feedback_timer > 0:
            self.draw_feedback()
            
    def draw_feedback(self):
        alpha = min(255, self.feedback_timer * 10)
        color_with_alpha = (self.feedback_color[0], self.feedback_color[1], self.feedback_color[2], alpha)
        
        # Полупрозрачный фон
        arcade.draw_lrbt_rectangle_filled(
            SCREEN_WIDTH // 2 - 400,
            SCREEN_WIDTH // 2 + 400,
            SCREEN_HEIGHT // 2 - 80,
            SCREEN_HEIGHT // 2 + 80,
            (0, 0, 0, alpha // 2)
        )
        
        # Текст
        lines = self.feedback_text.split('\n')
        for i, line in enumerate(lines):
            y_offset = (len(lines) - 1) * 20 - i * 40
            draw_text_with_outline(line,
                                  SCREEN_WIDTH // 2,
                                  SCREEN_HEIGHT // 2 + y_offset,
                                  self.feedback_color, 36)
        
    def draw_menu(self):
        # Фон
        arcade.set_background_color(COLORS["DARK_BLUE"])
        
        # Заголовок
        draw_text_with_outline("🎮 MINI GAMES 🎮", 
                             SCREEN_WIDTH // 2, 620,
                             COLORS["CYAN"], 60)
        
        # Монеты в углу
        draw_text_with_outline(f"💰 {self.total_coins}", 
                             100, 50,
                             COLORS["GOLD"], 32, anchor_x="left")
        
        # Статус звука
        if self.sound_enabled:
            draw_text_with_outline("🔊", SCREEN_WIDTH - 60, 50, COLORS["GREEN"], 32)
        else:
            draw_text_with_outline("🔇", SCREEN_WIDTH - 60, 50, COLORS["RED"], 32)
        
    def draw_select_game(self):
        arcade.set_background_color(COLORS["DARK_BLUE"])
        
        draw_text_with_outline("🎮 ВЫБЕРИ ИГРУ 🎮",
                             SCREEN_WIDTH // 2, 620,
                             COLORS["CYAN"], 50)
        
        # Только названия игр, без описаний под кнопками
        games = [
            ("🏁 ГОНКИ", 540, COLORS["RED"]),
            ("🎯 КЛИКЕР", 440, COLORS["YELLOW"]),
            ("💣 МИНЫ", 340, COLORS["PURPLE"]),
            ("🐺 ВОЛК И ЯЙЦА", 240, COLORS["BROWN"]),
        ]
        
        for game, y, color in games:
            draw_text_with_outline(game, SCREEN_WIDTH // 2, y, color, 28)
        
    def draw_racing_game(self):
        # Дорога
        arcade.set_background_color(COLORS["SKY_BLUE"])
        draw_rect_filled(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                        SCREEN_WIDTH, SCREEN_HEIGHT, COLORS["ROAD_GRAY"])
        
        # Разметка
        for lane in range(ROAD_LANES):
            lane_x = LANE_POSITIONS[lane]
            for i in range(0, SCREEN_HEIGHT, 40):
                y = (i + self.car_spawn_timer * 100) % SCREEN_HEIGHT
                draw_rect_filled(lane_x, y, 10, 20, COLORS["WHITE"])
        
        # Машины
        for car in self.cars:
            car.draw()
            
        # Игрок
        if self.player:
            self.player.draw()
        
        # Информация
        draw_text_with_outline(f"🎯 {self.score}", 
                             SCREEN_WIDTH // 2, 650,
                             COLORS["WHITE"], 40)
        
        draw_text_with_outline(f"УРОВЕНЬ {self.current_level}",
                             150, 650,
                             COLORS["YELLOW"], 24, anchor_x="left")
        
        draw_text_with_outline(f"🚗 {self.cars_dodged}",
                             SCREEN_WIDTH - 150, 650,
                             COLORS["GREEN"], 24, anchor_x="right")
        
    def draw_clicker_game(self):
        arcade.set_background_color(COLORS["DARK_BLUE"])
        
        # Таймер и счет
        draw_text_with_outline(f"⏰ {self.clicker_time:.1f}с",
                             SCREEN_WIDTH // 2, 620,
                             COLORS["YELLOW"], 40)
        
        draw_text_with_outline(f"💰 {self.clicker_score}",
                             SCREEN_WIDTH // 2, 560,
                             COLORS["GOLD"], 36)
        
        # Кружки
        for circle in self.clicker_circles:
            if circle.is_alive():
                circle.draw()
        
    def draw_mines_selection(self):
        arcade.set_background_color(COLORS["DARK_BLUE"])
        
        draw_text_with_outline("💣 ВЫБЕРИ СТАВКУ 💣",
                             SCREEN_WIDTH // 2, 600,
                             COLORS["CYAN"], 50)
        
        draw_text_with_outline("На поле 9x9 - половина мин",
                             SCREEN_WIDTH // 2, 540,
                             COLORS["WHITE"], 20)
        
        draw_text_with_outline("За каждую безопасную клетку +10%",
                             SCREEN_WIDTH // 2, 510,
                             COLORS["WHITE"], 20)
        
        draw_text_with_outline(f"💰 {self.total_coins}",
                             SCREEN_WIDTH // 2, 120,
                             COLORS["GOLD"], 28)
        
    def draw_mines_game(self):
        arcade.set_background_color(COLORS["DARK_BLUE"])
        
        if self.mines_game:
            self.mines_game.draw()
        
    def draw_wolf_game(self):
        if self.wolf_game:
            self.wolf_game.draw()
            
            # Проверка окончания игры
            if not self.wolf_game.game_active:
                self.end_wolf_game()
        
    def draw_game_over(self):
        # Затемненный фон
        arcade.draw_lrbt_rectangle_filled(
            0, SCREEN_WIDTH, 0, SCREEN_HEIGHT, (0, 0, 0, 200)
        )
        
        if hasattr(self, 'clicker_score') and self.clicker_score > 0:
            # Кликер статистика
            draw_text_with_outline("ИГРА ОКОНЧЕНА",
                                 SCREEN_WIDTH // 2, 500,
                                 COLORS["RED"], 60)
            
            draw_text_with_outline(f"💰 {self.clicker_score}",
                                 SCREEN_WIDTH // 2, 400,
                                 COLORS["GOLD"], 48)
        elif hasattr(self, 'wolf_game') and self.wolf_game and hasattr(self.wolf_game, 'score'):
            # Волк статистика
            draw_text_with_outline("ИГРА ОКОНЧЕНА",
                                 SCREEN_WIDTH // 2, 500,
                                 COLORS["RED"], 60)
            
            draw_text_with_outline(f"🐺 {self.wolf_game.score}",
                                 SCREEN_WIDTH // 2, 400,
                                 COLORS["GOLD"], 48)
        else:
            # Гонки статистика
            draw_text_with_outline("ГОНКА ОКОНЧЕНА",
                                 SCREEN_WIDTH // 2, 500,
                                 COLORS["RED"], 60)
            
            draw_text_with_outline(f"🎯 {self.score}",
                                 SCREEN_WIDTH // 2, 400,
                                 COLORS["GOLD"], 48)
            
            draw_text_with_outline(f"Уровень {self.current_level} | 🚗 {self.cars_dodged}",
                                 SCREEN_WIDTH // 2, 350,
                                 COLORS["WHITE"], 24)
        
    def draw_cases(self):
        arcade.set_background_color(COLORS["DARK_BLUE"])
        
        draw_text_with_outline("📦 КЕЙСЫ",
                             SCREEN_WIDTH // 2, 620,
                             COLORS["CYAN"], 50)
        
        draw_text_with_outline(f"💰 {self.total_coins}",
                             SCREEN_WIDTH // 2, 80,
                             COLORS["GOLD"], 28)
        
    def draw_skins(self):
        arcade.set_background_color(COLORS["DARK_BLUE"])
        
        draw_text_with_outline("🎨 СКИНЫ",
                             SCREEN_WIDTH // 2, 620,
                             COLORS["CYAN"], 50)
        
        active_skin = self._loaded_data.get("active_skin", "🚗 Синий автомобиль")
        draw_text_with_outline(f"АКТИВЕН: {active_skin}",
                             SCREEN_WIDTH // 2, 570,
                             COLORS["YELLOW"], 20)
        
        draw_text_with_outline(f"💰 {self.total_coins}",
                             SCREEN_WIDTH // 2, 80,
                             COLORS["GOLD"], 28)
        
    def draw_settings(self):
        arcade.set_background_color(COLORS["DARK_BLUE"])
        
        draw_text_with_outline("⚙️ НАСТРОЙКИ",
                             SCREEN_WIDTH // 2, 600,
                             COLORS["CYAN"], 50)
        
    def draw_stats(self):
        arcade.set_background_color(COLORS["DARK_BLUE"])
        
        draw_text_with_outline("🏆 СТАТИСТИКА",
                             SCREEN_WIDTH // 2, 600,
                             COLORS["CYAN"], 50)
        
        unlocked_count = sum(1 for s in self.skins if s.unlocked)
        
        stats = [
            f"💰 МОНЕТ: {self.total_coins}",
            f"🏁 РЕКОРД: {self.high_score}",
            f"🎨 СКИНОВ: {unlocked_count}/{len(self.skins)}",
            f"✨ АКТИВЕН: {self._loaded_data.get('active_skin', '🚗 Синий автомобиль')}",
        ]
        
        for i, stat in enumerate(stats):
            draw_text_with_outline(stat,
                                 SCREEN_WIDTH // 2, 450 - i * 60,
                                 COLORS["WHITE"], 24)
                                
    def on_update(self, delta_time):
        # Обновление таймера обратной связи
        if self.feedback_timer > 0:
            self.feedback_timer -= 1
            
        if self.game_state == GameState.RACING:
            self.game_update_racing(delta_time)
        elif self.game_state == GameState.CLICKER and self.clicker_active:
            self.game_update_clicker(delta_time)
        elif self.game_state == GameState.MINES_GAME and self.mines_game:
            if self.mines_game.game_over:
                self.end_mines_game()
        elif self.game_state == GameState.WOLF_GAME and self.wolf_game:
            self.wolf_game.update(delta_time)
                
    def game_update_racing(self, delta_time):
        self.current_level = 1 + self.score // 100
        speed_multiplier = 1.0 + (self.current_level - 1) * 0.1
        
        # Спавн машин
        self.car_spawn_timer += delta_time
        spawn_interval = max(0.3, 1.0 - self.current_level * 0.05)
        
        if self.car_spawn_timer > spawn_interval:
            self.cars.append(Car())
            self.car_spawn_timer = 0
            
        # Обновление машин
        for car in self.cars[:]:
            if car.update(speed_multiplier):
                self.cars.remove(car)
                self.score += 10
                self.cars_dodged += 1
                self.play_sound(self.click_sound)  # Звук при проезде машины
                
        # Проверка столкновений
        if self.player:
            player_left = self.player.x - self.player.size/2
            player_right = self.player.x + self.player.size/2
            player_top = self.player.y + self.player.size/2
            player_bottom = self.player.y - self.player.size/2
            
            for car in self.cars:
                car_left = car.x - car.width/2
                car_right = car.x + car.width/2
                car_top = car.y + car.height/2
                car_bottom = car.y - car.height/2
                
                if (player_right > car_left and player_left < car_right and
                    player_top > car_bottom and player_bottom < car_top):
                    self.play_sound(self.explosion_sound)  # Звук столкновения
                    self.end_racing_game()
                    return
                    
    def game_update_clicker(self, delta_time):
        self.clicker_time -= delta_time
        
        if self.clicker_time <= 0:
            self.end_clicker_game()
            return
        
        # Спавн кружков
        self.clicker_spawn_timer += delta_time
        if self.clicker_spawn_timer > 0.8:
            self.clicker_circles.append(ClickerCircle())
            self.clicker_spawn_timer = 0
        
        # Удаляем старые кружки
        self.clicker_circles = [c for c in self.clicker_circles if c.is_alive()]
                
    def on_key_press(self, key, modifiers):
        if self.game_state == GameState.RACING and self.player:
            if key in (arcade.key.LEFT, arcade.key.A):
                self.player.move_left()
                self.play_sound(self.click_sound)
            elif key in (arcade.key.RIGHT, arcade.key.D):
                self.player.move_right()
                self.play_sound(self.click_sound)  
            elif key == arcade.key.ESCAPE:
                self.end_racing_game()
        elif self.game_state == GameState.WOLF_GAME and self.wolf_game:
            self.wolf_game.on_key_press(key)
                
    def on_key_release(self, key, modifiers):
        if self.game_state == GameState.WOLF_GAME and self.wolf_game:
            self.wolf_game.on_key_release(key)
                
    def on_mouse_motion(self, x, y, dx, dy):
        for button in self.buttons:
            button.check_hover(x, y)
            
    def on_mouse_press(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT:
            for btn in self.buttons:
                if btn.check_hover(x, y) and btn.action:
                    btn.action()
                    return
            
            if self.game_state == GameState.CLICKER and self.clicker_active:
                for circle in self.clicker_circles[:]:
                    if circle.is_clicked(x, y) and circle.is_alive():
                        circle.clicked = True
                        self.clicker_score += 1
                        self.play_sound(self.coin_sound)  # Звук клика
                        self.show_feedback("+1", COLORS["GOLD"], 0.3)
                        return
            
            elif self.game_state == GameState.MINES_GAME and self.mines_game:
                row, col = self.mines_game.get_cell_at_pos(x, y)
                if row is not None and col is not None:
                    self.mines_game.click_cell(row, col)
                    if self.mines_game.game_over:
                        if self.mines_game.won:
                            self.play_sound(self.coin_sound)
                        else:
                            self.play_sound(self.explosion_sound)
                    return

def main():
    try:
        game = MiniGames()
        arcade.run()
    except Exception as e:
        print(f"⚠️ Ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()