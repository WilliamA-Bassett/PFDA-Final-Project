import pygame
import sys
import json


WIDTH = 768
HEIGHT = 704
TILESIZE = 32
OFFSET = 64


class Player():

    def __init__(self, pos, chain_length, sprite_path="graphics\spr_ball.png"):
        self.pos = pygame.Vector2(pos)
        self.image_default = pygame.image.load(sprite_path).convert_alpha()
        self.image = self.image_default
        self.rect = self.image.get_rect(center=pos)
        self.direction = pygame.Vector2(1,0).rotate(0)
        self.angle = 0
        self.turnbuffer = False
        self.dead = False
        self.win = False
        self.chain_length = chain_length + 1
        self.chains = []

    def draw(self, screen):
        if self.dead == False:
            self.image = pygame.transform.rotate(self.image_default, self.angle)
            self.direction = pygame.Vector2(1,0).rotate(-(self.angle))
            if self.win == False:
                self.pos += self.direction * TILESIZE
            self.rect = self.image.get_rect(center=self.pos)
            screen.blit(self.image, self.pos)

        chain = Chain(self.pos, self.chain_length, self.angle)
        self.chains.insert(0, chain)
        self._update_chains()
        for idx, chain in enumerate(self.chains):
            if idx != 0:
                chain.draw(screen)

    def _update_chains(self):
        for idx, chain in enumerate(self.chains):
            chain.update(self)
            if idx != 0:
                chain.check_collision(self)
            if chain.dead:
                del self.chains[idx]


class Collectable():

    def __init__(self, pos, sprite_path="graphics\spr_collect.png"):
        self.pos = pygame.Vector2(pos)
        self.image = pygame.image.load(sprite_path).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.collected = False
    
    def check_collision(self, player):
        if self.rect.colliderect(player.rect):
            player.chain_length = player.chain_length + 1
            self.collected = True

    def draw(self, screen):
        self.rect = self.image.get_rect(center=self.pos)
        screen.blit(self.image, self.pos)


class Wall():

    def __init__(self, pos, sprite_path="graphics\spr_wall.png"):
        self.pos = pygame.Vector2(pos)
        self.image = pygame.image.load(sprite_path).convert_alpha()
        self.rect = self.image.get_rect(center=pos)

    def check_collision(self, player):
        if self.rect.colliderect(player.rect):
            player.dead = True

    def draw(self, screen):
        self.rect = self.image.get_rect(center=self.pos)
        screen.blit(self.image, self.pos)

class BGTile():

    def __init__(self, pos, sprite_path="graphics\spr_wall.png"):
        self.pos = pygame.Vector2(pos)
        self.image = pygame.image.load(sprite_path).convert_alpha()
        self.image.set_alpha(50)
        self.rect = self.image.get_rect(center=pos)

    def draw(self, screen):
        self.rect = self.image.get_rect(center=self.pos)
        screen.blit(self.image, self.pos)


class Semiwall():

    def __init__(self, pos, angle, sprite_path="graphics\spr_semiwall.png"):
        self.pos = pygame.Vector2(pos)
        self.image_default = pygame.image.load(sprite_path).convert_alpha()
        self.image = pygame.transform.rotate(self.image_default, angle)
        self.angle = angle
        self.rect = self.image.get_rect(center=pos)

    def check_collision(self, player):
        if self.rect.colliderect(player.rect) and (
            (player.angle < 180 and self.angle == player.angle + 180) or 
            (player.angle > 90 and self.angle == player.angle - 180)
            ):
            player.dead = True

    def draw(self, screen):
        self.rect = self.image.get_rect(center=self.pos)
        screen.blit(self.image, self.pos)


class Portal():

    def __init__(self, pos1, pos2, sprite_path):
        self.pos1 = pygame.Vector2(pos1)
        self.pos2 = pygame.Vector2(pos2)
        self.point1 = pos1
        self.point2 = pos2
        self.image = pygame.image.load(sprite_path).convert_alpha()
        self.rect1 = self.image.get_rect(center=pos1)
        self.rect2 = self.image.get_rect(center=pos2)

    def check_collision(self, player):
        if self.rect1.colliderect(player.rect):
            player.pos = self.point2
        if self.rect2.colliderect(player.rect):
            player.pos = self.point1

    def draw(self, screen):
        self.rect1 = self.image.get_rect(center=self.pos1)
        self.rect2 = self.image.get_rect(center=self.pos2)
        screen.blit(self.image, self.pos1)
        screen.blit(self.image, self.pos2)


class Chain():

    def __init__(self, pos, life, angle, sprite_path="graphics\spr_chain.png"):
        self.pos = pygame.Vector2(pos)
        self.image = pygame.image.load(sprite_path).convert_alpha()
        self.image = pygame.transform.rotate(self.image, angle)
        self.rect = self.image.get_rect(center=pos)
        self.life = life
        self.dead = False

    def update(self, player):
        if player.dead == False and player.win == False:
            if self.life != 0:
                self.life = self.life - 1
            else:
                self.dead = True

    def check_collision(self, player):
        if self.rect.colliderect(player.rect) and player.win == False:
            player.dead = True

    def draw(self, screen):
        if self.dead:
            return
        self.rect = self.image.get_rect(center=self.pos)
        screen.blit(self.image, self.pos)
        

class Level():

    def __init__(self):
        self.tiles = []
        self.tiles_bg = []
        self.collect_positions = []
        self.portal_positions = [
            [],
            [],
            [],
            []
        ]
        self.collect_counter = 0
        self.collectable = Collectable((0,0))
        self.start_x = 0
        self.start_y = 0
        self.start_angle = 0

    def load_level(self, level):
        with open(f"levels\level_{level}.json", "r") as file:
            data = json.load(file)

        for row_idx, row in enumerate(data["tiles"]):
            for col_idx, tile_id in enumerate(row):
                if tile_id == 0:
                    bg = BGTile((col_idx * TILESIZE, (row_idx * TILESIZE) + OFFSET))
                    self.tiles_bg.append(bg)
                if tile_id == 1:
                    wall = Wall((col_idx * TILESIZE, (row_idx * TILESIZE) + OFFSET))
                    self.tiles.append(wall)
                elif tile_id > 1 and tile_id < 6:
                    semiwall = Semiwall((col_idx * TILESIZE, (row_idx * TILESIZE) + OFFSET), ((tile_id - 2) * 90))
                    self.tiles.append(semiwall)
                    bg = BGTile((col_idx * TILESIZE, (row_idx * TILESIZE) + OFFSET))
                    self.tiles_bg.append(bg)
                elif tile_id > 5 and tile_id < 10:
                    portal_id = tile_id - 6
                    self.portal_positions[portal_id].append((col_idx * TILESIZE, (row_idx * TILESIZE) + OFFSET))
                    bg = BGTile((col_idx * TILESIZE, (row_idx * TILESIZE) + OFFSET))
                    self.tiles_bg.append(bg)

        for idx, pos in enumerate(self.portal_positions):
            if len(pos) != 0:
                portal = Portal(pos[0], pos[1], f"graphics\spr_portal_{idx}.png")
                self.tiles.append(portal)

        for pos in data["collect_positions"]:
            self.collect_positions.append(pos)

        self.start_x = data["start"][0] * TILESIZE
        self.start_y = (data["start"][1] * TILESIZE) + OFFSET
        self.start_angle = data["start_angle"]

    def tile_collision(self, player):
        for tile in self.tiles:
            tile.check_collision(player)

    def update_collect(self, player):
        col_pos = self.collect_positions[self.collect_counter]
        col_x = col_pos[0]
        col_y = col_pos[1]
        self.collectable = Collectable((col_x * TILESIZE, (col_y * TILESIZE) + OFFSET))

        self.collectable.check_collision(player)
        if self.collectable.collected == True:
            self.collect_counter = self.collect_counter + 1
            self.collectable.collected = False

        if self.collect_counter == 10:
            player.win = True
    
    def draw(self, surface):
        for tile in self.tiles:
            tile.draw(surface)
        self.collectable.draw(surface)

    def draw_bg(self, surface):
        for tile in self.tiles_bg:
            tile.draw(surface)


def main():
    pygame.init()
    pygame.display.set_caption("Chainlinked")
    clock = pygame.time.Clock()
    resolution = (WIDTH, HEIGHT)
    screen = pygame.display.set_mode(resolution, pygame.SCALED)
    is_fullscreen = False
    level_id = 1
    font = pygame.font.SysFont("ocraextended", 32)
    title_font = pygame.font.SysFont("ocraextended", 64)

    player = Player((0,0), 1)
    level = Level()

    state = 1
    wait_count = 0
    deaths = 0

    while True:
        black = pygame.Color(0, 0, 0)
        white = pygame.Color(255, 255, 255)
        screen.fill(black)
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    is_fullscreen = not is_fullscreen
                    if is_fullscreen:
                        screen = pygame.display.set_mode(
                            resolution, pygame.SCALED | pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode(resolution, pygame.SCALED)

        match state:
            case 0:
                player.turnbuffer = False
                for event in events:
                    if event.type == pygame.KEYDOWN and player.win == False:
                        if event.key == pygame.K_UP and player.angle != 270 and not player.turnbuffer:
                            player.angle = 90
                            player.turnbuffer = True
                        if event.key == pygame.K_DOWN and player.angle != 90 and not player.turnbuffer:
                            player.angle = 270
                            player.turnbuffer = True
                        if event.key == pygame.K_LEFT and player.angle != 0 and not player.turnbuffer:
                            player.angle = 180
                            player.turnbuffer = True
                        if event.key == pygame.K_RIGHT and player.angle != 180 and not player.turnbuffer:
                            player.angle = 0
                            player.turnbuffer = True

                level.draw_bg(screen)
                player.draw(screen)

                level.tile_collision(player)
                level.update_collect(player)
                level.draw(screen)

                score_text = font.render(f"Chains: {level.collect_counter}/10", False, white)
                score_rect = score_text.get_rect(center=(WIDTH//4, 32))
                deaths_text = font.render(f"Deaths: {deaths}", False, white)
                deaths_rect = deaths_text.get_rect(center=((WIDTH//4)*3, 32))
                screen.blit(score_text, score_rect)
                screen.blit(deaths_text, deaths_rect)

                if player.dead:
                    wait_count = wait_count + 1
                    if wait_count > 8:
                        deaths = deaths + 1
                        wait_count = 0
                        state = 2
                if player.win:
                    wait_count = wait_count + 1
                    if wait_count > 32:
                        level_id = level_id + 1
                        wait_count = 0
                        state = 2

            case 1:
                title_text = title_font.render("CHAINLINKED", False, white)
                title_rect = title_text.get_rect(center=(WIDTH//2, (HEIGHT//2) - 32))
                press_text = font.render("Press SPACE to Start", False, white)
                press_rect = press_text.get_rect(center=(WIDTH//2, (HEIGHT//2) + 32))
                screen.blit(title_text, title_rect)
                screen.blit(press_text, press_rect)

                for event in events:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_SPACE:
                            state = 2

            case 2:
                if level_id < 9:
                    level_text = title_font.render(f"Level {level_id}", False, white)
                    level_rect = level_text.get_rect(center=(WIDTH//2, HEIGHT//2))
                    screen.blit(level_text, level_rect)

                    wait_count = wait_count + 1
                    if wait_count > 16:
                        level.tiles = []
                        level.tiles_bg = []
                        level.collect_positions = []
                        level.portal_positions = [
                            [],
                            [],
                            [],
                            []
                        ]
                        level.load_level(level_id)
                        player = Player((level.start_x, level.start_y), 0)
                        player.angle = level.start_angle
                        level.collect_counter = 0
                        wait_count = 0
                        state = 0
                else:
                    win_text = title_font.render("You Win!", False, white)
                    win_rect = win_text.get_rect(center=(WIDTH//2, (HEIGHT//2) - 32))
                    finaldeaths_text = font.render(f"Total Deaths: {deaths}", False, white)
                    finaldeaths_rect = finaldeaths_text.get_rect(center=(WIDTH//2, (HEIGHT//2) + 32))
                    screen.blit(win_text, win_rect)
                    screen.blit(finaldeaths_text, finaldeaths_rect)

        pygame.display.flip()
        clock.tick(8)



if __name__ == "__main__":
    main()