# Game options / settings
TITLE = "Space Jumper!"
WIDTH = 480
HEIGHT = 600
FPS = 60
FONT_NAME = 'Impact'
HS_FILE = "highscore.txt"
SPRITESHEET = "spritesheet_players.png"


# Player properties
PLAYER_ACC = 0.5
PLAYER_FRICTION = -0.10
PLAYER_GRAV = 0.5
PLAYER_JUMP = 20

# Game properties
BOOST_POWER = 40
POW_SPAWN_PCT = 10
MOB_FREQ = 5000
PLAYER_LAYER = 2
PLATFORM_LAYER = 1
POW_LAYER = 1
MOB_LAYER = 2
SPARK_LAYER = 0

# Staring platform
PLATFORM_LIST = [(0, HEIGHT - 55),
                 (WIDTH / 2 - 100, HEIGHT * 3 / 5),
                 (400, HEIGHT - 480),
                 (1030, 600),
                 (100, 100)
                 ]


# Defines the colours
WHITE = (255,255,255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
PINK = (254,121,166)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
DARKBLUE = (9, 0, 51)
BGCOLOR = DARKBLUE
