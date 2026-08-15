import pygame
import sys
import os
import random

pygame.init()

WIDTH, HEIGHT = 1000, 600
FPS = 60
TILE = 36

GRAVITY = 0.75
MOVE_SPEED = 5
JUMP = -13
MAX_FALL = 18

ROOT = os.path.dirname(os.path.abspath(__file__))


def find_dir(*names):
    for name in names:
        path = os.path.join(ROOT, name)
        if os.path.isdir(path):
            return path
    return None


# The program checks several possible folder layouts automatically.
TILES_DIR = find_dir(
    "assets/Tiles", "assets/tiles", "Tiles", "tiles"
)

CHAR_DIR = find_dir(
    "assets/Tiles/characters",
    "assets/tiles/characters",
    "assets/characters",
    "Tiles/characters"
)

BG_DIR = find_dir(
    "assets/Tiles/backgrounds",
    "assets/tiles/backgrounds",
    "assets/backgrounds",
    "Tiles/backgrounds"
)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pixel Adventure")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 26, True)
BIG = pygame.font.SysFont("arial", 64, True)
SMALL = pygame.font.SysFont("arial", 20, True)


def load_img(folder, number, size=None):
    if not folder:
        return None

    path = os.path.join(folder, f"tile_{number:04d}.png")

    if not os.path.exists(path):
        return None

    try:
        image = pygame.image.load(path).convert_alpha()

        if size:
            image = pygame.transform.scale(image, size)

        return image
    except pygame.error:
        return None


def load_all(folder):
    result = []

    if not folder:
        return result

    for i in range(250):
        path = os.path.join(folder, f"tile_{i:04d}.png")

        if not os.path.exists(path):
            continue

        try:
            result.append(
                pygame.image.load(path).convert_alpha()
            )
        except pygame.error:
            pass

    return result


tiles = load_all(TILES_DIR)
chars = load_all(CHAR_DIR)
backgrounds = load_all(BG_DIR)


def scaled(image, size=(TILE, TILE)):
    if image is None:
        return None

    return pygame.transform.scale(image, size)


# Basic Kenney tiles.
# If a selected image is missing, the game uses a fallback.
GROUND_IMG = scaled(load_img(TILES_DIR, 0))
PLATFORM_IMG = scaled(load_img(TILES_DIR, 2))
SPIKE_IMG = scaled(load_img(TILES_DIR, 1))

# Decorative/object images. The game has fallbacks if these numbers
# are different in your downloaded version.
COIN_IMG = scaled(load_img(TILES_DIR, 40))
KEY_IMG = scaled(load_img(TILES_DIR, 42))
DOOR_IMG = scaled(load_img(TILES_DIR, 43))


def fallback_tile(image, color):
    if image:
        return image

    surface = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    surface.fill(color)
    return surface


GROUND_IMG = fallback_tile(GROUND_IMG, (116, 76, 43))
PLATFORM_IMG = fallback_tile(PLATFORM_IMG, (139, 91, 52))
SPIKE_IMG = fallback_tile(SPIKE_IMG, (210, 50, 50))


def R(x, y, w, h):
    return pygame.Rect(x, y, w, h)


class Coin:
    def __init__(self, x, y):
        self.rect = R(x, y, 22, 22)
        self.alive = True
        self.anim = random.random() * 6.28

    def update(self):
        self.anim += 0.12

    def draw(self, camera):
        if not self.alive:
            return

        if COIN_IMG:
            image = COIN_IMG
            rect = image.get_rect(
                center=(
                    self.rect.centerx - camera,
                    self.rect.centery
                )
            )
            screen.blit(image, rect)
        else:
            x = self.rect.centerx - camera
            y = self.rect.centery

            pygame.draw.circle(
                screen, (255, 210, 40), (x, y), 9
            )

            pygame.draw.circle(
                screen, (255, 240, 100), (x, y), 5
            )


class Key:
    def __init__(self, x, y, color):
        self.rect = R(x, y, 24, 24)
        self.color = color
        self.alive = True

    def draw(self, camera):
        if not self.alive:
            return

        if KEY_IMG:
            rect = KEY_IMG.get_rect(
                center=(
                    self.rect.centerx - camera,
                    self.rect.centery
                )
            )
            screen.blit(KEY_IMG, rect)
            return

        colors = {
            "gold": (255, 210, 40),
            "blue": (60, 130, 255),
            "red": (230, 60, 60)
        }

        color = colors[self.color]

        x = self.rect.centerx - camera
        y = self.rect.centery

        pygame.draw.circle(screen, color, (x - 5, y), 7, 3)
        pygame.draw.line(
            screen, color, (x, y), (x + 10, y), 4
        )
        pygame.draw.line(
            screen, color, (x + 6, y), (x + 6, y + 5), 3
        )
        pygame.draw.line(
            screen, color, (x + 10, y), (x + 10, y + 5), 3
        )


class Door:
    def __init__(self, x, y, color):
        self.rect = R(x, y - TILE * 2, TILE, TILE * 2)
        self.color = color
        self.open = False

    def draw(self, camera):
        if self.open:
            return

        if DOOR_IMG:
            for y in range(
                self.rect.top,
                self.rect.bottom,
                TILE
            ):
                screen.blit(
                    DOOR_IMG,
                    (self.rect.x - camera, y)
                )
            return

        colors = {
            "gold": (230, 180, 40),
            "blue": (60, 110, 220),
            "red": (210, 50, 50)
        }

        color = colors[self.color]
        rect = self.rect.move(-camera, 0)

        pygame.draw.rect(
            screen, color, rect, border_radius=5
        )

        pygame.draw.circle(
            screen,
            (40, 40, 40),
            (rect.right - 10, rect.centery),
            3
        )


class Checkpoint:
    def __init__(self, x, y):
        self.rect = R(x, y - 70, 35, 70)
        self.active = False

    def draw(self, camera):
        x = self.rect.x - camera

        pygame.draw.line(
            screen,
            (80, 60, 40),
            (x + 5, self.rect.top),
            (x + 5, self.rect.bottom),
            4
        )

        color = (
            (70, 220, 100)
            if self.active
            else (180, 180, 180)
        )

        pygame.draw.polygon(
            screen,
            color,
            [
                (x + 7, self.rect.top + 5),
                (x + 32, self.rect.top + 15),
                (x + 7, self.rect.top + 25)
            ]
        )


class Exit:
    def __init__(self, x, y):
        self.rect = R(x, y - 72, 54, 72)
        self.open = False

    def draw(self, camera):
        rect = self.rect.move(-camera, 0)

        pygame.draw.rect(
            screen,
            (80, 45, 30),
            rect,
            border_radius=5
        )

        color = (
            (100, 210, 255)
            if self.open
            else (100, 100, 100)
        )

        pygame.draw.rect(
            screen,
            color,
            rect.inflate(-12, -12),
            border_radius=4
        )

        if not self.open:
            pygame.draw.rect(
                screen,
                (230, 190, 50),
                (
                    rect.centerx - 3,
                    rect.centery - 3,
                    6,
                    12
                )
            )


class Enemy:
    def __init__(self, x, y, left, right):
        self.rect = R(x, y - 32, 32, 32)
        self.left = left
        self.right = right
        self.vx = 2
        self.dead = False

    def update(self, solids):
        if self.dead:
            return

        self.rect.x += self.vx

        if (
            self.rect.left <= self.left
            or self.rect.right >= self.right
        ):
            self.vx *= -1

        for solid in solids:
            if (
                self.rect.bottom <= solid.top + 10
                and abs(self.rect.bottom - solid.top) < 15
            ):
                self.rect.bottom = solid.top
                break

    def draw(self, camera):
        if self.dead:
            return

        x = self.rect.x - camera

        if chars:
            image = scaled(chars[0], (34, 34))

            if image:
                if self.vx < 0:
                    image = pygame.transform.flip(
                        image, True, False
                    )

                screen.blit(
                    image,
                    (x, self.rect.y)
                )
                return

        pygame.draw.rect(
            screen,
            (210, 70, 80),
            (x, self.rect.y, 32, 32),
            border_radius=6
        )

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (x + 10, self.rect.y + 10),
            4
        )

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (x + 22, self.rect.y + 10),
            4
        )


class Player:
    def __init__(self, x, y):
        self.rect = R(x, y, 30, 34)

        self.vx = 0
        self.vy = 0

        self.grounded = False
        self.facing = 1

        self.lives = 3
        self.coins = 0

        self.keys = {
            "gold": 0,
            "blue": 0,
            "red": 0
        }

        self.spawn = (x, y)
        self.invulnerable = 0
        self.anim = 0

    def reset(self, position=None):
        x, y = position or self.spawn

        self.rect.topleft = (x, y)
        self.vx = 0
        self.vy = 0
        self.grounded = False
        self.invulnerable = 60

    def jump(self):
        if self.grounded:
            self.vy = JUMP
            self.grounded = False

    def hurt(self):
        if self.invulnerable > 0:
            return False

        self.lives -= 1
        self.reset()

        return self.lives <= 0

    def update(self, solids):
        keyboard = pygame.key.get_pressed()

        self.vx = 0

        if (
            keyboard[pygame.K_a]
            or keyboard[pygame.K_LEFT]
        ):
            self.vx = -MOVE_SPEED
            self.facing = -1

        if (
            keyboard[pygame.K_d]
            or keyboard[pygame.K_RIGHT]
        ):
            self.vx = MOVE_SPEED
            self.facing = 1

        self.rect.x += self.vx

        for solid in solids:
            if self.rect.colliderect(solid):
                if self.vx > 0:
                    self.rect.right = solid.left
                elif self.vx < 0:
                    self.rect.left = solid.right

        self.vy += GRAVITY
        self.vy = min(self.vy, MAX_FALL)

        old_bottom = self.rect.bottom

        self.rect.y += self.vy
        self.grounded = False

        for solid in solids:
            if self.rect.colliderect(solid):
                if self.vy >= 0 and old_bottom <= solid.top + 5:
                    self.rect.bottom = solid.top
                    self.vy = 0
                    self.grounded = True

                elif self.vy < 0:
                    self.rect.top = solid.bottom
                    self.vy = 0

        if self.invulnerable > 0:
            self.invulnerable -= 1

        self.anim += 1

    def draw(self, camera):
        if (
            self.invulnerable
            and (self.invulnerable // 5) % 2 == 0
        ):
            return

        image = None

        if chars:
            index = (
                self.anim // 10
            ) % min(4, len(chars))

            image = scaled(
                chars[index],
                (36, 36)
            )

        if image:
            if self.facing < 0:
                image = pygame.transform.flip(
                    image, True, False
                )

            screen.blit(
                image,
                (
                    self.rect.x - camera,
                    self.rect.y - 2
                )
            )
        else:
            pygame.draw.rect(
                screen,
                (60, 120, 240),
                self.rect.move(-camera, 0),
                border_radius=5
            )


LEVELS = [
    {
        "width": 5000,
        "start": (80, 430),

        "ground": [
            R(0, 540, 900, 100),
            R(1050, 540, 850, 100),
            R(2050, 540, 900, 100),
            R(3100, 540, 1900, 100)
        ],

        "platforms": [
            R(420, 450, 160, 24),
            R(700, 380, 150, 24),
            R(1180, 450, 150, 24),
            R(1450, 390, 150, 24),
            R(1740, 450, 150, 24),
            R(2200, 430, 160, 24),
            R(2500, 350, 160, 24),
            R(2800, 430, 150, 24),
            R(3350, 450, 170, 24),
            R(3700, 390, 160, 24),
            R(4050, 330, 180, 24),
            R(4500, 430, 170, 24)
        ],

        "spikes": [
            R(620, 504, 36, 36),
            R(900, 504, 36, 36),
            R(936, 504, 36, 36),
            R(1380, 504, 36, 36),
            R(1900, 504, 36, 36),
            R(2930, 504, 36, 36),
            R(3520, 504, 36, 36),
            R(3880, 354, 36, 36)
        ],

        "coins": [
            (250, 470),
            (450, 410),
            (730, 340),
            (1210, 410),
            (1490, 350),
            (1770, 410),
            (2240, 390),
            (2540, 310),
            (2840, 390),
            (3380, 410),
            (3730, 350),
            (4080, 290),
            (4540, 390)
        ],

        "keys": [
            (1600, 330, "gold"),
            (3750, 330, "blue")
        ],

        "doors": [
            (1900, 540, "gold"),
            (4300, 540, "blue")
        ],

        "enemies": [
            (800, 508, 650, 880),
            (1300, 508, 1100, 1750),
            (2400, 398, 2200, 2750),
            (3450, 508, 3200, 3900)
        ],

        "checkpoints": [
            (2050, 540),
            (3500, 540)
        ],

        "exit": (4800, 540)
    },

    {
        "width": 5600,
        "start": (80, 430),

        "ground": [
            R(0, 540, 700, 100),
            R(850, 540, 700, 100),
            R(1700, 540, 600, 100),
            R(2450, 540, 900, 100),
            R(3650, 540, 1950, 100)
        ],

        "platforms": [
            R(620, 420, 130, 24),
            R(920, 440, 140, 24),
            R(1200, 350, 160, 24),
            R(1500, 430, 150, 24),
            R(1800, 400, 150, 24),
            R(2050, 330, 160, 24),
            R(2250, 430, 140, 24),
            R(2600, 420, 160, 24),
            R(2900, 350, 170, 24),
            R(3200, 430, 160, 24),
            R(3800, 420, 150, 24),
            R(4100, 340, 170, 24),
            R(4450, 420, 150, 24),
            R(4800, 350, 180, 24)
        ],

        "spikes": [
            R(350, 504, 36, 36),
            R(700, 504, 36, 36),
            R(1060, 504, 36, 36),
            R(1550, 504, 36, 36),
            R(1950, 504, 36, 36),
            R(2300, 504, 36, 36),
            R(3350, 504, 36, 36),
            R(3900, 504, 36, 36),
            R(4650, 504, 36, 36)
        ],

        "coins": [
            (200, 470),
            (650, 350),
            (950, 400),
            (1240, 310),
            (1530, 390),
            (1840, 360),
            (2090, 290),
            (2290, 390),
            (2640, 380),
            (2940, 310),
            (3240, 390),
            (3840, 380),
            (4140, 300),
            (4490, 380),
            (4840, 310)
        ],

        "keys": [
            (1350, 280, "gold"),
            (3000, 280, "blue"),
            (4550, 350, "red")
        ],

        "doors": [
            (1680, 540, "gold"),
            (3500, 540, "blue"),
            (5200, 540, "red")
        ],

        "enemies": [
            (500, 508, 300, 680),
            (1050, 508, 900, 1450),
            (1850, 508, 1750, 2250),
            (2750, 508, 2500, 3300),
            (3900, 508, 3700, 4400),
            (4700, 508, 4500, 5100)
        ],

        "checkpoints": [
            (1700, 540),
            (3500, 540),
            (4400, 540)
        ],

        "exit": (5450, 540)
    },

    {
        "width": 6500,
        "start": (80, 430),

        "ground": [
            R(0, 540, 650, 100),
            R(800, 540, 700, 100),
            R(1650, 540, 750, 100),
            R(2750, 540, 850, 100),
            R(3900, 540, 900, 100),
            R(5050, 540, 1450, 100)
        ],

        "platforms": [
            R(550, 400, 150, 24),
            R(850, 430, 150, 24),
            R(1100, 340, 170, 24),
            R(1380, 420, 150, 24),
            R(1700, 390, 160, 24),
            R(1980, 300, 160, 24),
            R(2200, 420, 150, 24),
            R(2500, 350, 160, 24),
            R(2850, 420, 150, 24),
            R(3100, 320, 170, 24),
            R(3400, 400, 160, 24),
            R(3950, 430, 150, 24),
            R(4200, 340, 170, 24),
            R(4500, 420, 160, 24),
            R(4800, 300, 180, 24),
            R(5200, 420, 160, 24),
            R(5500, 350, 180, 24),
            R(5900, 420, 160, 24)
        ],

        "spikes": [
            R(250, 504, 36, 36),
            R(650, 504, 36, 36),
            R(1500, 504, 36, 36),
            R(2100, 504, 36, 36),
            R(2600, 504, 36, 36),
            R(3600, 504, 36, 36),
            R(4300, 504, 36, 36),
            R(5000, 504, 36, 36),
            R(5750, 504, 36, 36)
        ],

        "coins": [
            (150, 470),
            (580, 360),
            (900, 390),
            (1140, 300),
            (1420, 380),
            (1740, 350),
            (2020, 260),
            (2240, 380),
            (2540, 310),
            (2890, 380),
            (3140, 280),
            (3440, 360),
            (3990, 390),
            (4240, 300),
            (4540, 390),
            (4840, 260),
            (5240, 390),
            (5540, 320),
            (5940, 390)
        ],

        "keys": [
            (1270, 280, "gold"),
            (2550, 290, "blue"),
            (4780, 240, "red")
        ],

        "doors": [
            (1550, 540, "gold"),
            (2650, 540, "blue"),
            (5000, 540, "red")
        ],

        "enemies": [
            (450, 508, 250, 620),
            (1000, 508, 850, 1450),
            (1800, 508, 1700, 2350),
            (2950, 508, 2800, 3500),
            (4050, 508, 3900, 4800),
            (5300, 508, 5100, 5700),
            (6000, 508, 5800, 6350)
        ],

        "checkpoints": [
            (1650, 540),
            (3900, 540),
            (5050, 540)
        ],

        "exit": (6350, 540)
    }
]


def create_level(data):
    coins = [
        Coin(x, y)
        for x, y in data["coins"]
    ]

    keys = [
        Key(x, y, color)
        for x, y, color in data["keys"]
    ]

    doors = [
        Door(x, y, color)
        for x, y, color in data["doors"]
    ]

    enemies = [
        Enemy(x, y, left, right)
        for x, y, left, right in data["enemies"]
    ]

    checkpoints = [
        Checkpoint(x, y)
        for x, y in data["checkpoints"]
    ]

    exit_object = Exit(*data["exit"])

    return (
        coins,
        keys,
        doors,
        enemies,
        checkpoints,
        exit_object
    )


def draw_background(camera, level_index):
    screen.fill((120, 205, 230))

    if backgrounds:
        image = scaled(
            backgrounds[level_index % len(backgrounds)],
            (WIDTH, HEIGHT)
        )

        if image:
            screen.blit(image, (0, 0))
            return

    for i in range(12):
        x = i * 300 - int(camera * 0.25) % 300
        y = 100 + (i % 3) * 35

        pygame.draw.circle(
            screen,
            (190, 230, 240),
            (x, y),
            35
        )

        pygame.draw.circle(
            screen,
            (190, 230, 240),
            (x + 35, y + 5),
            28
        )


def draw_tiled_rect(rect, image, camera):
    for x in range(rect.left, rect.right, TILE):
        for y in range(rect.top, rect.bottom, TILE):
            screen.blit(
                image,
                (x - camera, y)
            )


def draw_level(
    data,
    camera,
    coins,
    keys,
    doors,
    enemies,
    checkpoints,
    exit_object,
    level_index
):
    draw_background(camera, level_index)

    for ground in data["ground"]:
        draw_tiled_rect(
            ground,
            GROUND_IMG,
            camera
        )

    for platform in data["platforms"]:
        draw_tiled_rect(
            platform,
            PLATFORM_IMG,
            camera
        )

    for spike in data["spikes"]:
        for x in range(
            spike.left,
            spike.right,
            TILE
        ):
            screen.blit(
                SPIKE_IMG,
                (x - camera, spike.top)
            )

    for coin in coins:
        coin.draw(camera)

    for key in keys:
        key.draw(camera)

    for door in doors:
        door.draw(camera)

    for checkpoint in checkpoints:
        checkpoint.draw(camera)

    exit_object.draw(camera)

    for enemy in enemies:
        enemy.draw(camera)


def center_text(text, font, y, color=(255, 255, 255)):
    image = font.render(
        text,
        True,
        color
    )

    screen.blit(
        image,
        image.get_rect(
            center=(WIDTH // 2, y)
        )
    )


def draw_hud(player, level_number, doors):
    panel = pygame.Surface(
        (WIDTH, 52),
        pygame.SRCALPHA
    )

    panel.fill(
        (20, 25, 35, 180)
    )

    screen.blit(panel, (0, 0))

    text = (
        f"LEVEL {level_number}    "
        f"♥ {player.lives}    "
        f"COINS {player.coins}    "
        f"KEYS {sum(player.keys.values())}"
    )

    screen.blit(
        FONT.render(
            text,
            True,
            (255, 255, 255)
        ),
        (15, 12)
    )

    opened = sum(
        door.open
        for door in doors
    )

    goal = FONT.render(
        f"DOORS {opened}/{len(doors)}",
        True,
        (255, 220, 80)
    )

    screen.blit(
        goal,
        (
            WIDTH - goal.get_width() - 15,
            12
        )
    )


def run():
    state = "MENU"

    level_index = 0
    data = LEVELS[level_index]

    player = Player(*data["start"])

    (
        coins,
        keys,
        doors,
        enemies,
        checkpoints,
        exit_object
    ) = create_level(data)

    camera = 0
    respawn = data["start"]

    message = ""
    message_timer = 0

    while True:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if event.key == pygame.K_SPACE:

                    if state == "MENU":
                        state = "PLAY"

                    elif state == "PLAY":
                        player.jump()

                    elif state == "DEAD":

                        if player.lives <= 0:
                            player = Player(
                                *data["start"]
                            )

                            respawn = data["start"]

                            (
                                coins,
                                keys,
                                doors,
                                enemies,
                                checkpoints,
                                exit_object
                            ) = create_level(data)

                        state = "PLAY"
                        player.reset(respawn)

                    elif state == "COMPLETE":

                        level_index += 1

                        if level_index >= len(LEVELS):
                            state = "WIN"

                        else:
                            data = LEVELS[level_index]

                            player = Player(
                                *data["start"]
                            )

                            (
                                coins,
                                keys,
                                doors,
                                enemies,
                                checkpoints,
                                exit_object
                            ) = create_level(data)

                            respawn = data["start"]
                            camera = 0
                            state = "PLAY"

                    elif state == "WIN":

                        level_index = 0
                        data = LEVELS[0]

                        player = Player(
                            *data["start"]
                        )

                        (
                            coins,
                            keys,
                            doors,
                            enemies,
                            checkpoints,
                            exit_object
                        ) = create_level(data)

                        respawn = data["start"]
                        camera = 0
                        state = "MENU"

                if (
                    event.key == pygame.K_r
                    and state == "PLAY"
                ):
                    player.reset(respawn)

        if state == "PLAY":

            solids = (
                data["ground"]
                + data["platforms"]
                + [
                    door.rect
                    for door in doors
                    if not door.open
                ]
            )

            player.update(solids)

            # Coins
            for coin in coins:
                if coin.alive:
                    coin.update()

                    if player.rect.colliderect(
                        coin.rect
                    ):
                        coin.alive = False
                        player.coins += 1

            # Keys
            for key in keys:
                if (
                    key.alive
                    and player.rect.colliderect(
                        key.rect
                    )
                ):
                    key.alive = False
                    player.keys[key.color] += 1

                    message = (
                        f"{key.color.upper()} KEY!"
                    )
                    message_timer = 90

            # Doors
            for door in doors:
                if (
                    not door.open
                    and player.rect.colliderect(
                        door.rect
                    )
                ):
                    if player.keys[door.color] > 0:
                        player.keys[door.color] -= 1
                        door.open = True

                        message = "DOOR OPENED!"
                        message_timer = 90

            # Checkpoints
            for checkpoint in checkpoints:
                if player.rect.colliderect(
                    checkpoint.rect
                ):
                    if not checkpoint.active:

                        for other in checkpoints:
                            other.active = False

                        checkpoint.active = True

                        respawn = (
                            checkpoint.rect.x,
                            checkpoint.rect.bottom - 35
                        )

                        player.spawn = respawn

                        message = "CHECKPOINT!"
                        message_timer = 90

            # Enemies
            for enemy in enemies:
                enemy.update(
                    data["ground"]
                    + data["platforms"]
                )

                if (
                    not enemy.dead
                    and player.rect.colliderect(
                        enemy.rect
                    )
                ):
                    # Jump on enemy
                    if (
                        player.vy > 0
                        and
                        player.rect.bottom
                        - enemy.rect.top < 18
                    ):
                        enemy.dead = True
                        player.vy = -8
                        player.coins += 1

                    elif player.invulnerable <= 0:
                        if player.hurt():
                            state = "DEAD"

            # Spikes
            for spike in data["spikes"]:
                if player.rect.colliderect(spike):
                    if player.hurt():
                        state = "DEAD"
                    break

            # Falling into a hole
            if player.rect.top > HEIGHT + 150:
                if player.hurt():
                    state = "DEAD"

            # Exit opens after every door is opened
            all_doors_open = all(
                door.open
                for door in doors
            )

            exit_object.open = all_doors_open

            if (
                player.rect.colliderect(
                    exit_object.rect
                )
                and all_doors_open
            ):
                state = "COMPLETE"

            # Camera
            target = (
                player.rect.centerx
                - WIDTH * 0.35
            )

            camera = max(
                0,
                min(
                    target,
                    data["width"] - WIDTH
                )
            )

            if message_timer > 0:
                message_timer -= 1

        # ---------------- DRAW ----------------

        if state == "MENU":

            screen.fill((70, 170, 205))

            center_text(
                "PIXEL ADVENTURE",
                BIG,
                190
            )

            center_text(
                "SPACE - START",
                FONT,
                280
            )

            center_text(
                "A/D or ARROWS - MOVE",
                SMALL,
                325
            )

            center_text(
                "SPACE - JUMP    R - RESPAWN    ESC - EXIT",
                SMALL,
                355
            )

            center_text(
                "3 LEVELS • KEYS • DOORS • ENEMIES • CHECKPOINTS",
                SMALL,
                410
            )

        elif state == "PLAY":

            draw_level(
                data,
                camera,
                coins,
                keys,
                doors,
                enemies,
                checkpoints,
                exit_object,
                level_index
            )

            player.draw(camera)

            draw_hud(
                player,
                level_index + 1,
                doors
            )

            if message_timer > 0:
                center_text(
                    message,
                    FONT,
                    90,
                    (255, 230, 90)
                )

        elif state == "DEAD":

            draw_level(
                data,
                camera,
                coins,
                keys,
                doors,
                enemies,
                checkpoints,
                exit_object,
                level_index
            )

            center_text(
                "YOU DIED",
                BIG,
                220,
                (255, 80, 80)
            )

            if player.lives > 0:
                center_text(
                    f"LIVES LEFT: {player.lives}",
                    FONT,
                    290
                )
            else:
                center_text(
                    "NO LIVES LEFT",
                    FONT,
                    290,
                    (255, 80, 80)
                )

            center_text(
                "SPACE - CONTINUE",
                FONT,
                350
            )

        elif state == "COMPLETE":

            draw_level(
                data,
                camera,
                coins,
                keys,
                doors,
                enemies,
                checkpoints,
                exit_object,
                level_index
            )

            center_text(
                "LEVEL COMPLETE!",
                BIG,
                220,
                (255, 230, 80)
            )

            center_text(
                "SPACE - NEXT LEVEL",
                FONT,
                300
            )

        elif state == "WIN":

            screen.fill((50, 150, 190))

            center_text(
                "YOU WIN!",
                BIG,
                210,
                (255, 230, 80)
            )

            center_text(
                "ALL 3 LEVELS COMPLETE",
                FONT,
                290
            )

            center_text(
                "SPACE - MENU",
                FONT,
                350
            )

        pygame.display.flip()


if __name__ == "__main__":
    run()
