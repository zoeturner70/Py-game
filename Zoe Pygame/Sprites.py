# Sprite classes for platform game
import pygame as pg
from Settings import *
from random import choice, randrange
vec = pg.math.Vector2


class Spritesheet:
    # Utility class for loading and reading spritesheets
    def __init__(self, filename):
        self.spritesheet = pg.image.load(filename).convert()

    def get_image(self, x, y, width, height):
        # Grabs an image out of the spritesheet
        image = pg.Surface((width, height))
        image.blit(self.spritesheet, (0,0),(x, y, width, height))
        image = pg.transform.scale(image, (width // 2, height // 2))
        return image
    


class Player(pg.sprite.Sprite):

    def __init__(self, game):
        self._layer = PLAYER_LAYER
        self.groups = game.all_sprites
        pg.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.walking = False
        self.jumping = False
        self.current_frame = 0
        self.last_update = 0 
        self.load_images()
        self.image = self.standing_frames[0]
        self.rect = self.image.get_rect()
        self.rect.center = (40, HEIGHT - 100)
        self.pos = vec(40, HEIGHT - 100)
        self.vel = vec(0, 0)
        self.acc = vec(0, 0)

    def load_images(self):
        # Sets the idle standing animation
        self.standing_frames = [self.game.spritesheet.get_image(384, 1280, 128, 256),
                                self.game.spritesheet.get_image(384, 512, 128, 256)]
        for frame in self.standing_frames:
            frame.set_colorkey(BLACK)
        # Sets the walking to the right animation
        self.walk_frames_r = [self.game.spritesheet.get_image(256, 1792, 128, 256),
                              self.game.spritesheet.get_image(256, 1536, 128, 256)]
        # Sets the walking to the left animation by flipping the walking to the right animatio
        self.walk_frames_l = []
        for frame in self.walk_frames_r:
            frame.set_colorkey(BLACK)
            self.walk_frames_l.append(pg.transform.flip(frame, True, False))
        # Sets the jumping animation
        self.jump_frame = self.game.spritesheet.get_image(768, 1536, 128, 256)
        self.jump_frame.set_colorkey(BLACK)
    

    def jump_cut(self):
        # For a smoother jump
        if self.jumping and self.vel.y < 0:
            self.vel.y *= 0.5  
    
    
    def jump(self):
        # Jump only is standing on a platform
        self.rect.x += 2
        hits = pg.sprite.spritecollide(self, self.game.platforms, False)
        self.rect.x -= 2
        if hits and not self.jumping:
            self.game.jump_sound.play()
            self.jumping = True
            self.vel.y = -PLAYER_JUMP

    def update(self):
        self.animate()
        self.acc = vec(0, PLAYER_GRAV)
        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT]:
            self.acc.x = -PLAYER_ACC
        if keys[pg.K_RIGHT]:
            self.acc.x = PLAYER_ACC
        
        # Applies the friction
        self.acc.x += self.vel.x * PLAYER_FRICTION  
        # Equations of motion 
        self.vel += self.acc
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0
        self.pos += self.vel + 0.5 * self.acc
        # Wrap around the side of the screen
        if self.pos.x > WIDTH + self.rect.width / 2:
            self.pos.x = 0 - self.rect.width / 2
        if self.pos.x < 0 - self.rect.width / 2:
            self.pos.x = WIDTH +self.rect.width / 2

        self.rect.midbottom = self.pos

    def animate(self):
        # Works out the time in game of "now"
        now = pg.time.get_ticks()
        # If walkinging
        if self.vel.x !=0:
            self.walking = True
        else:
            self.walking = False
        # Show walking animation
        if self.walking:
            if now -self.last_update > 200:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.walk_frames_l)
                bottom = self.rect.bottom
                if self.vel.x > 0 :
                    self.image = self.walk_frames_r[self.current_frame]
                else:
                    self.image = self.walk_frames_l[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        self.mask = pg.mask.from_surface(self.image)

        
        # Does the idle animation if jump or walk hasnt been pressed within 400 milliseconds
        if not self.jumping and not self.walking:
            if now - self.last_update > 400:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.standing_frames)
                bottom = self.rect.bottom
                self.image = self.standing_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom



class Platform(pg.sprite.Sprite):
    def __init__ (self, game, x ,y):
        self._layer = PLATFORM_LAYER
        self.groups = game.all_sprites, game.platforms
        pg.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.image = choice(self.game.stone_images)
        self.rect = self.image.get_rect()


        self.image.set_colorkey(BLACK)

        self.rect.x = x
        self.rect.y = y
        if randrange(100) < POW_SPAWN_PCT:
            Pow(self.game, self)

class Pow(pg.sprite.Sprite):
    def __init__ (self, game, plat):
        self._layer = POW_LAYER
        self.groups = game.all_sprites, game.powerups
        pg.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.plat = plat
        self.type = choice(['boost'])
        self.image = self.game.pow_img
        self.image.set_colorkey(WHITE)
        self.rect = self.image.get_rect()
        self.rect.centerx = self.plat.rect.centerx
        self.rect.bottom = self.plat.rect.top - 30
        self.image = pg.transform.scale(self.game.pow_img, (50,50))

    def update(self):
        self.rect.bottom = self.plat.rect.top - 5
        if not self.game.platforms.has(self.plat):
            self.kill()

class Mob(pg.sprite.Sprite):
    def __init__ (self, game):
        self._layer = MOB_LAYER
        self.groups = game.all_sprites, game.mobs
        pg.sprite.Sprite.__init__(self, self.groups)
        self.game = game

        self.image = choice(self.game.mob_img)

        self.image.set_colorkey(BLACK)

        self.rect = self.image.get_rect()
        self.rect.centerx = choice([-100, WIDTH + 100])
        self.vx = randrange (1,4)
        if self.rect.centerx > WIDTH:
            self.vx *= -1
        self.rect.y = randrange(HEIGHT //2)
        self.vy = 0
        # Makes smoother
        self.dy = 0.25

    def update(self):
        self.rect.x += self.vx
        self.vy += self.dy
        if self.vy > 3 or self.vy < -3:
            self.dy *= -1
        center = self.rect.center

        self.rect = self.image.get_rect()
        self.mask = pg.mask.from_surface(self.image)
        self.rect.center = center
        self.rect.y += self.vy
        if self.rect.left > WIDTH + 100 or self.rect.right < -100:
            self.kill()

class Spark(pg.sprite.Sprite):
    def __init__ (self, game):
        self._layer = SPARK_LAYER
        self.groups = game.all_sprites, game.sparks
        pg.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.image = choice(self.game.spark_images)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()

        self.rect.x = randrange(WIDTH - self.rect.width)
        self.rect.y = randrange(-500, -50)

    def update(self):
        if self.rect.top > HEIGHT *2:
            self.kill()