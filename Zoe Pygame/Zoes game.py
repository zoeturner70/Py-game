# Jumpy - platform game
# Art from Kenney.nl
# Mob design by AurynSky at https://opengameart.org/content/ufos
# CakeTown by Mathew Pablo at https://opengameart.org/content/caketown-cuteplayful
# Happy Walk by Jobromedia at https://opengameart.org/content/happy-walk



# Imports pygame
# Shorted to pg to save time
import pygame as pg
import random
# Imports the Settings file
from Settings import *
# Imports the Sprites file
from Sprites import *

from os import path

class Game:
     def __init__(self):
          # Initalise game window
          pg.init()
          pg.mixer.init()
          self.screen = pg.display.set_mode((WIDTH, HEIGHT))
          pg.display.set_caption (TITLE)
          self.clock = pg.time.Clock()
          self.running = True 
          self.font_name = pg.font.match_font(FONT_NAME)
          self.load_data()

     def load_data(self):
          # Loads data - high score
          self.dir = path.dirname(__file__)
          img_dir = path.join(self.dir, 'img')

          with open(path.join(self.dir, HS_FILE), 'w') as f:
               try:
                    self.highscore = int(f.read())
               except:
                    self.highscore = 0
          # Loads the spritesheet image
          self.spritesheet = Spritesheet(path.join(img_dir, SPRITESHEET))
          
          # Pow star image
          self.pow_img = pg.image.load(path.join(img_dir, "star.png")).convert()

          # Mob images
          self.mob_img = []
          for i in range(1, 5):
               self.mob_img.append(pg.image.load(path.join(img_dir, 'UFO {}.png'.format(i))).convert())


          # Platform images
          self.stone_images = []
          for i in range(1, 5):
               self.stone_images.append(pg.image.load(path.join(img_dir, 'stone {}.png'.format(i))).convert())

          # Sparkle
          self.spark_images = []
          for i in range(1, 12):
               self.spark_images.append(pg.image.load(path.join(img_dir, 'spark {}.png'.format(i))).convert())

          # Load sounds
          self.snd_dir = path.join(self.dir, 'snd')
          self.jump_sound = pg.mixer.Sound(path.join(self.snd_dir, 'Jump.wav'))
          self.boost_sound = pg.mixer.Sound(path.join(self.snd_dir, 'Boost.wav'))
          self.death_sound = pg.mixer.Sound(path.join(self.snd_dir, 'death.wav'))

     def new(self): 
          # Start a new game
          self.score = 0
          self.all_sprites = pg.sprite.LayeredUpdates()
          self.platforms = pg.sprite.Group()
          self.powerups = pg.sprite.Group()
          self.mobs = pg.sprite.Group()
          self.sparks = pg.sprite.Group()
          self.player = Player(self)
          # Adds the platforms
          for plat in PLATFORM_LIST:
               Platform(self,*plat)
          self.mob_timer = 0
          pg.mixer.music.load(path.join(self.snd_dir, 'Happy walk.ogg'))
          for i in range(1):
               c = Spark(self)
               c.rect.y +=500
          self.run()

     def run(self):
          # Game loop
          pg.mixer.music.play(loops=-1)
          self.playing = True
          while self.playing:
               self.clock.tick(FPS)
               self.events()
               self.update()
               self.draw()
          pg.mixer.music.fadeout(500)


     def update(self):
          # Game loop - update
          self.all_sprites.update()

          # Spawn a mob
          now = pg.time.get_ticks()
          if now - self.mob_timer > 5000 +random.choice([-1000, -500, 0, 500, 10000]):
               self.mob_timer = now
               Mob(self)
          # Checking if bunny hits a mob
          mob_hits = pg.sprite.spritecollide(self.player, self.mobs, False, pg.sprite.collide_mask)
          if mob_hits:
               self.death_sound.play()
               self.playing = False

          # Checks if player hits the platform - only if falling downwards
          if self.player.vel.y > 0:
               hits = pg.sprite.spritecollide(self.player, self.platforms, False)
               if hits:
                    lowest = hits[0]
                    for hit in hits:
                         if hit.rect.bottom > lowest.rect.bottom:
                              lowest = hit
                    # Establishes when bunny falls of the edge of a platform
                    if self.player.pos.x < lowest.rect.right +10 and \
                         self.player.pos.x > lowest.rect.left -10:
                         # Puts the bunny on top of the platforms
                         if self.player.pos.y < lowest.rect.centery:
                              self.player.pos.y = lowest.rect.top
                              self.player.vel.y = 0
                              self.player.jumping = False

          # If the player reaches 1/4 of the screen - view moves up
          if self.player.rect.top <= HEIGHT/ 4:
               if random.randrange(100) <15:
                    Spark(self)
               self.player.pos.y += max(abs(self.player.vel.y), 2)
               for spark in self.sparks:
                    spark.rect.y += max(abs(self.player.vel.y /2), 2)
               for mob in self.mobs:
                    mob.rect.y += max(abs(self.player.vel.y), 2)
               for plat in self.platforms:
                    plat.rect.y += max(abs(self.player.vel.y), 2)
                    # Deletes platforms that scroll off the screen
                    if plat.rect.top >= HEIGHT:
                         plat.kill()
                         self.score += 10
          # If player hits a star power up
          pow_hits = pg.sprite.spritecollide(self.player, self.powerups, True)
          for pow in pow_hits:
               if pow.type == 'boost':
                    self.boost_sound.play()
                    self.player.vel.y = -BOOST_POWER
                    self.player.jumping = False
          # Death 
          if self.player.rect.bottom > HEIGHT:
               for sprite in self.all_sprites:
                    sprite.rect.y -= max(self.player.vel.y, 10)
                    if sprite.rect.bottom < 0:
                         sprite.kill()
          if len(self.platforms) == 0:
               self.death_sound.play()
               self.playing = False

          # Spawns new platforms to keep same amount of platforms
          while len(self.platforms) < 5:
               width = random.randrange(50, 100)
               Platform(self, random.randrange(0, WIDTH-width),
                         random.randrange(-75, -30))

     
     def events(self):
          # Game loop - events
          for event in pg.event.get():
               # Checks for closing window
               if event.type == pg.QUIT:
                    if self.playing:
                         self.playing = False
                    self.running = False
               if event.type == pg.KEYDOWN:
                    if event.key == pg.K_SPACE:
                         self.player.jump()
               if event.type == pg.KEYUP:
                    if event.key == pg.K_SPACE:
                         self.player.jump_cut()


     def draw(self):
          #game loop - draw
          self.screen.fill(BGCOLOR)
          self.all_sprites.draw(self.screen)
          self.draw_text(str(self.score),22, WHITE, WIDTH / 15, 15)
          # After drawing everything, flip the display
          pg.display.flip()

     def show_start_screen(self):
          # Game splash / start screen
          pg.mixer.music.load(path.join(self.snd_dir, 'Caketown 1.ogg'))
          pg.mixer.music.play(loops=-1)
          self.screen.fill(BGCOLOR)
          self.draw_text(TITLE, 50, WHITE, WIDTH / 2, HEIGHT / 4)
          self.draw_text("Arrows to move and Space to jump!", 22, WHITE, WIDTH / 2, HEIGHT / 2)
          self.draw_text("Press any key to play!", 22, WHITE, WIDTH / 2, HEIGHT *3/4 )
          self.draw_text("High score: " + str(self.highscore), 22, WHITE, WIDTH / 2, 15)
          pg.display.flip()
          self.wait_for_key()
          pg.mixer.music.fadeout(500)

     def show_go_screen(self):
          # Game over / continue
          if not self.running:
               return
          pg.mixer.music.load(path.join(self.snd_dir, 'Caketown 1.ogg'))
          pg.mixer.music.play(loops=-1)
          self.screen.fill(BGCOLOR)
          self.draw_text("GAME OVER!", 50, WHITE, WIDTH / 2, HEIGHT / 4)
          self.draw_text("Score: " + str(self.score), 22, WHITE, WIDTH / 2, HEIGHT / 2)
          self.draw_text("Press any key to play again!", 22, WHITE, WIDTH / 2, HEIGHT *3/4 )
          if self.score > self.highscore:
               self.highscore = self.score
               self.draw_text("New High Score!", 22, WHITE, WIDTH / 2, HEIGHT / 2 + 40)
               with open(path.join(self.dir, HS_FILE), 'w') as f:
                    f.write(str(self.score))
          else: 
               self.draw_text("High score: " + str(self.highscore), 22, WHITE, WIDTH / 2, HEIGHT / 2 + 40)

          pg.display.flip()
          self.wait_for_key()
          pg.mixer.music.fadeout(500)

     def wait_for_key(self):
          waiting = True
          while waiting:
               self.clock.tick(FPS)
               for event in pg.event.get():
                    if event.type == pg.QUIT:
                         waiting = False
                         self.running = False
                    if event.type == pg.KEYUP:
                         waiting = False



     def draw_text(self, text, size, color, x, y):
          font = pg.font.Font(self.font_name, size)
          text_surface = font.render(text, True, color)
          text_rect = text_surface.get_rect()
          text_rect.midtop = (x, y)
          self.screen.blit(text_surface, text_rect)


g = Game()

g.show_start_screen()
while g.running:
     g.new()
     g.show_go_screen()

pg.quit()


