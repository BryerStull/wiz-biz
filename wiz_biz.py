import pygame
import random
import sys

pygame.init()


WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Wiz Biz - Structured Wireframe")

clock = pygame.time.Clock()
FPS = 60
font = pygame.font.SysFont(None, 36)

# -----------------------
# GAME STATE
# -----------------------
game_state = "MENU"

# -----------------------
# PLAYER
# -----------------------
GROUND_LEVEL = 360
player = pygame.Rect( 50, 0, 36, 48)
GROUND_Y = GROUND_LEVEL - player.height
player.y = GROUND_Y
player_vel_y = 0
gravity = 0.8
jump_strength = -14
on_ground = True
bg_scroll = 0
spawn_delay = 2000
start_time = pygame.time.get_ticks()



landing_dust = []
screen_shake = 0

# ground
ground_img = pygame.image.load("ground.png").convert_alpha()
ground_h = ground_img.get_height()
ground_w = ground_img.get_width()
GROUND_LEVEL = 360
GROUND_Y = GROUND_LEVEL - ground_h

sky_img = pygame.image.load("sky.png").convert_alpha()
hills_img = pygame.image.load("hills.png").convert_alpha()
mid_img = pygame.image.load("midground.png").convert_alpha()

sky_w = sky_img.get_width()
hills_w = hills_img.get_width()
mid_w = mid_img.get_width()


evil_mushroom_img = pygame.image.load("evil_mushroom.png").convert_alpha()
rock_enemy_img = pygame.image.load("rock_enemy.png").convert_alpha()

evil_mushroom_img = pygame.transform.scale(evil_mushroom_img, (64, 64))
rock_enemy_img = pygame.transform.scale(rock_enemy_img, (64, 64))
if player.bottom >= GROUND_Y:
    player.bottom = GROUND_Y
    player_vel_y = 0
    on_ground = True

enemies = []
enemy_timer = 0
enemy_delay = 2500   # spawn every 2.5 seconds

fireballs = []
fireball_speed = 10
fireball_cost = 10

mana = 100
max_mana = 100
score = 0
stage = 1

double_jump_unlocked = False
extra_jump_available = False

# -----------------------
# OBSTACLES
# -----------------------
obstacles = []
obstacle_timer = 0
obstacle_delay = 1100
obstacle_speed = 6

# -----------------------
# MANA ORBS (NEW)
# -----------------------
mana_orbs = []
mana_orb_timer = 0
mana_orb_delay = 3000

# -----------------------
# MINI GAME
# -----------------------
bar_x = 100
bar_speed = 5
bar_direction = 1
success_count = 0
fail_count = 0

def reset_runner():
    global obstacles, mana_orbs, enemies, fireballs
    global score, mana, enemy_timer, obstacle_timer, mana_orb_timer

    obstacles = []
    mana_orbs = []
    enemies = []
    fireballs = []

    enemy_timer = 0
    obstacle_timer = 0
    mana_orb_timer = 0

    score = 0
    mana = max_mana

    player.x = 50
    player.bottom = GROUND_Y

def spawn_obstacle():
    obstacle_type = random.choice(["mushroom", "rock"])

    if obstacle_type == "mushroom":
        img = evil_mushroom_img
        rect = pygame.Rect(WIDTH, 0, 40, 50)   # smaller hitbox
        rect.bottom = GROUND_Y + 4

    else:  # rock
        img = rock_enemy_img
        rect = pygame.Rect(WIDTH, 0, 48, 32)   # rock hitbox
        rect.bottom = GROUND_Y + 6

    obstacle = {
        "rect": rect,
        "img": img
    }

    obstacles.append(obstacle)

def spawn_mana_orb():
    orb = pygame.Rect(WIDTH, random.randint(220, 300), 20, 20)
    mana_orbs.append(orb)

def spawn_enemy():
    
    width = 40
    height = 64
    enemy = {
        "rect": pygame.Rect(WIDTH, GROUND_Y - height, width, height),
        "state": "IDLE",
        "anim_index": 0,
        "anim_speed": 0.15,
        "vx": -obstacle_speed,
        "defeated_timer": 0
    }
    enemies.append(enemy)



# -----------------------
# LOAD WIZARD ANIMATION (16x16 frames, horizontal)
# -----------------------

sprite_sheet = pygame.image.load("player_wizard_run.png").convert_alpha()
enemy_sheet = pygame.image.load("intern.png").convert_alpha()

ENEMY_FRAME_WIDTH = enemy_sheet.get_width() // 14
ENEMY_FRAME_HEIGHT = enemy_sheet.get_height()

enemy_frames = []
for i in range(14):
    frame = enemy_sheet.subsurface(
        (i * ENEMY_FRAME_WIDTH, 0, ENEMY_FRAME_WIDTH, ENEMY_FRAME_HEIGHT)
    )
    frame = pygame.transform.scale(frame, (64, 64))
    enemy_frames.append(frame)

FRAME_WIDTH = 16
FRAME_HEIGHT = 16

wizard_frames = []

FRAME_COUNT = sprite_sheet.get_width() // FRAME_WIDTH

for i in range(FRAME_COUNT):
    frame = sprite_sheet.subsurface(
        (i * FRAME_WIDTH, 0, FRAME_WIDTH, FRAME_HEIGHT)
    )
    frame = pygame.transform.scale(frame, (64, 64))  # scale up for visibility
    wizard_frames.append(frame)

animation_index = 0
animation_speed = 0.15


# MAIN LOOP
running = True
while running:
    dt = clock.tick(FPS)
    

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # menu
        if game_state == "MENU":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    game_state = "RUNNER"

        # runner
        elif game_state == "RUNNER":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if on_ground:
                        player_vel_y = jump_strength
                        on_ground = False
                        mana -= 5
                        if double_jump_unlocked:
                            extra_jump_available = True
                    elif double_jump_unlocked and extra_jump_available:
                        player_vel_y = jump_strength
                        extra_jump_available = False
                elif event.key == pygame.K_f:
                    if mana >= fireball_cost:
                        fireball = pygame.Rect(player.right, player.centery - 5, 12, 10)
                        fireballs.append(fireball)
                        mana -= fireball_cost

        # mini game(will eventually have more than just one)
        elif game_state == "MINIGAME":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if 350 < bar_x < 450:
                        success_count += 1
                    else:
                        fail_count += 1

        # GAME OVER
        elif game_state == "GAME_OVER":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    reset_runner()
                    game_state = "MENU"

    # Update

    # MENU
    if game_state == "MENU":
        text = font.render("WIZ BIZ - Press ENTER to Start", True, (255,255,255))
        screen.blit(text, (200, 180))

    # RUNNER

    elif game_state == "RUNNER":

        bg_scroll += obstacle_speed
        
        # Scroll calculations
        hills_scroll = bg_scroll * 0.3
        mid_scroll = bg_scroll * 0.6

        # SKY
        screen.blit(sky_img, (0, 0))

        # HILLS (far background)
        x_start = -(hills_scroll % hills_w)
        for i in range(WIDTH // hills_w + 2):
            screen.blit(hills_img, (x_start + i * hills_w, GROUND_LEVEL - hills_img.get_height()))

        # MIDGROUND (trees layer)
        x_start = -(mid_scroll % mid_w)
        for i in range(WIDTH // mid_w + 2):
            screen.blit(mid_img, (x_start + i * mid_w, GROUND_LEVEL - mid_img.get_height()))
        

        
        x_start = -(bg_scroll % ground_w)
        tiles_needed = WIDTH // ground_w + 2
        for i in range(tiles_needed):
            x = x_start + i * ground_w
            screen.blit(ground_img, (x , GROUND_Y))
    
        for dust in landing_dust[:]:
            dust["radius"] += 2
            if dust["radius"] > 20:
                landing_dust.remove(dust)
        
        

        
        # Player physics
        player_vel_y += gravity
        player.y += player_vel_y

        if player.bottom >= GROUND_Y:
            if not on_ground:
                landing_dust.append({
                    "x": player.centerx,
                    "y": GROUND_Y,
                    "radius": 5
                })

            player.bottom = GROUND_Y
            player_vel_y = 0
            on_ground = True
            extra_jump_available = False
        else:
            on_ground = False

        # Spawn obstacles
        obstacle_timer += dt
        if obstacle_timer > obstacle_delay:
            spawn_obstacle()
            obstacle_timer = 0
        

        # Spawn mana orb
        mana_orb_timer += dt
        if mana_orb_timer > mana_orb_delay:
            spawn_mana_orb()
            mana_orb_timer = 0

        #spawn enemy
        enemy_timer += dt
        if enemy_timer > enemy_delay:
            spawn_enemy()
            enemy_timer = 0

        # Move obstacles
        for obstacle in obstacles:
            obstacle["rect"].x -= obstacle_speed
        obstacles = [obs for obs in obstacles if obs["rect"].right > -50]

        #Move enemies
        for enemy in enemies[:]:
            if enemy["state"] == "IDLE":
                enemy["rect"].x += enemy["vx"]

                enemy["anim_index"] += enemy["anim_speed"]
                if enemy["anim_index"] >= 2:
                    enemy["anim_index"] = 0
            
            elif enemy["state"] == "BURN":
                enemy["rect"].x -= obstacle_speed
                enemy["rect"].x -= enemy["vx"]

                enemy["vx"] *= 0.9
                enemy["anim_index"] += enemy["anim_speed"] + 0.05

                if enemy["anim_index"] >= 10:
                    enemy["state"] = "DEFEATED"
                    enemy["defeated_timer"] = 60
                    enemy["vx"] = 0
                
            elif enemy["state"] == "DEFEATED":
                enemy["rect"].x -= obstacle_speed
                enemy["defeated_timer"] -= 1

                if enemy["defeated_timer"] <= 0 or enemy["rect"].right <0:
                    enemies.remove(enemy)
                    continue
                    

        # Move mana orbs
        for orb in mana_orbs:
            orb.x -= obstacle_speed
        mana_orbs = [orb for orb in mana_orbs if orb.x > -50]

        # Move fireballs
        for fireball in fireballs:
            fireball.x += fireball_speed
        fireballs = [f for f in fireballs if f.x < WIDTH + 50]

        # Collision with obstacles
        for obstacle in obstacles:
            if player.colliderect(obstacle["rect"]):
                game_state = "GAME_OVER"

        # Collision with mana orbs
        for orb in mana_orbs[:]:
            if player.colliderect(orb):
                mana += 20
                if mana > max_mana:
                    mana = max_mana
                mana_orbs.remove(orb)

        # Collision with enemies
        for enemy in enemies:
            if enemy["state"] == "IDLE":
                if player.colliderect(enemy["rect"]):
                    game_state = "GAME_OVER"

        # fireball collision with enemies
        for fireball in fireballs[:]:
            for enemy in enemies[:]:
                if fireball.colliderect(enemy["rect"]):
                    enemy["state"] = "BURN"
                    enemy["anim_index"] = 0
                    enemy["vx"] = -2
                    fireballs.remove(fireball)
                    screen_shake = 10

                    #drop orb
                    drop = pygame.Rect(enemy["rect"].centerx, enemy["rect"].centery, 12, 12)
                    mana_orbs.append(drop)

                    break

        # Score progression
        score += 1

        if score > 1000:
            game_state = "ARRIVAL"

        if mana <= 0:
            game_state = "GAME_OVER"
        
        #screen shaking effect
        if screen_shake > 0:
            shake_x = random.randint(-3,3)
            shake_y = random.randint(-3,3)
            screen_shake -= 1
        else:
            shake_x = 0
            shake_y = 0

        # DRAW

        if on_ground:
            animation_index += animation_speed
            if animation_index >= len(wizard_frames):
                animation_index = 0
        else:   
            animation_index = 0

        current_frame = wizard_frames[int(animation_index)]
        sprite_x = player.x - 14
        sprite_y = player.y - 16
        screen.blit(current_frame, (sprite_x + shake_x, sprite_y + shake_y))

        for dust in landing_dust:
            pygame.draw.circle(screen,(180,180,180), (dust["x"], dust["y"]), dust["radius"], 2)

        for obstacle in obstacles:
            img = obstacle["img"]
            rect = obstacle["rect"]

            draw_x = rect.x - (img.get_width() - rect.width) // 2
            draw_y = rect.y - (img.get_height() - rect.height)

            screen.blit(img, (draw_x, draw_y))

        for orb in mana_orbs:
            pygame.draw.circle(screen, (0,200,255), orb.center, 10)

        for enemy in enemies:
            frame_index = 0

            if enemy["state"] == "IDLE":
                frame_index = int(enemy["anim_index"])
            elif enemy["state"] == "BURN":
                frame_index = 3 + int(enemy["anim_index"])
            elif enemy["state"] == "DEFEATED":
                frame_index = 13

            screen.blit(enemy_frames[frame_index], enemy["rect"])

        for fireball in fireballs:
            pygame.draw.rect(screen, (255, 120, 0), fireball)

        

        score_text = font.render(f"Score: {score}", True, (0,0,0))
        
        pygame.draw.rect(screen, (0, 0, 0), (10, 40, 200, 20), 2)
        pygame.draw.rect(screen, (0, 0, 255), (10, 40, 200 * (mana / max_mana), 20))

        screen.blit(score_text, (10,10))
    

    # arrival at checkpoint job site
    elif game_state == "ARRIVAL":
        text = font.render("Arrived at Job Site!", True, (0,0,0))
        screen.blit(text, (260, 180))
        pygame.display.flip()
        pygame.time.delay(2000)

        success_count = 0
        fail_count = 0
        game_state = "MINIGAME"

    # mini game
    elif game_state == "MINIGAME":

        bar_x += bar_speed * bar_direction
        if bar_x > 600 or bar_x < 100:
            bar_direction *= -1

        pygame.draw.rect(screen, (0,0,0), (100,200,500,20))
        pygame.draw.rect(screen, (0,255,0), (350,200,100,20))
        pygame.draw.rect(screen, (0,0,255), (bar_x,190,10,40))

        info = font.render("Press SPACE to Cast Spell!", True, (0,0,0))
        screen.blit(info, (220,150))

        result = font.render(f"Success: {success_count}  Fail: {fail_count}", True, (0,0,0))
        screen.blit(result, (250,250))

        if success_count >= 3:
            game_state = "UPGRADE"
        if fail_count >= 3:
            game_state = "GAME_OVER"

    # Ugrades
    elif game_state == "UPGRADE":
        text = font.render("New Spell Learned: DOUBLE JUMP!", True, (0,0,0))
        screen.blit(text, (180,180))
        pygame.display.flip()
        pygame.time.delay(2000)

        double_jump_unlocked = True
        stage += 1
        obstacle_speed += 2
        reset_runner()
        game_state = "RUNNER"

    # GAME OVER
    elif game_state == "GAME_OVER":
        text = font.render("GAME OVER - Press R to Restart", True, (200,0,0))
        screen.blit(text, (180,180))

    pygame.display.flip()

pygame.quit()
sys.exit()