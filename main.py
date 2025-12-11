import pygame
import random
import os

total_time = 0
MOVE_COOLDOWN = 15
FPS = 60
VELOCITY = 80 / 0.25
# pygame setup
pygame.init()
pygame.mixer.init()

pygame.mixer.music.load(os.path.join("assets","ES_Freezing Hands Meet Piano - Harry Edvino.mp3"))
pygame.mixer.music.set_volume(0.3)
pygame.mixer.music.play(loops=-1)

screen = pygame.display.set_mode((1280, 720))
CENTER = screen.get_rect().center

player_pos = pygame.Vector2(CENTER[0],CENTER[1])


x_offset, y_offset = 100, 100
pos_incr = 80

time_to_invert = random.randint(60,300)
is_inverted = False
font = pygame.font.Font(None, 48) 
inverse_notif = font.render("GO HOME. YOUR DRUNNK. ,.", True, (255, 0, 0))  
text_rect = inverse_notif.get_rect(center=(400, 300))


def load_limit_img(filepath):
    img = pygame.image.load(filepath).convert_alpha()
    img = pygame.transform.scale_by(img, 0.1)
    return img

LIMIT_IMAGES_RAW = [[os.path.join("assets","close_up.png"),os.path.join("assets","open_up.png")],[os.path.join("assets","close_down.png"),os.path.join("assets","open_down.png")],[os.path.join("assets","close_left.png"),os.path.join("assets","open_left.png")],[os.path.join("assets","close_right.png"),os.path.join("assets","open_right.png")]]
limit_imgs = list()
for direction in LIMIT_IMAGES_RAW:
    next_imgs = list()
    for open_state in direction:
        next_imgs.append(load_limit_img(open_state))
    limit_imgs.append(next_imgs)
OPEN_ANIMATE_COOLDOWN = 30
next_open_timer = 0
open_state = 0

# Water level
water_img = pygame.image.load(os.path.join("assets","pngtree-red-soda-cup-with-straw-for-cold-drinks-isolated-on-transparent-png-image_15841663.png")).convert_alpha()
water_img = pygame.transform.scale_by(water_img, 0.5)
water_pos = pygame.Vector2(10,100)
water_level = 100
WATER_DRAIN_RATE = 8
WATER_GAIN_RATE = 30
WATER_LEVEL_MAX = 100

# (Borgor) Physics
GRAVITY_ACC = 10*9.8
BORGOR_MAX_X_VEL = 50

borgor_img = pygame.image.load(os.path.join("assets","pngtree-juicy-burgers-with-a-transparent-background-png-image_9002761.png")).convert_alpha()
borgor_img = pygame.transform.scale_by(borgor_img, 0.1)
borgor_vel = pygame.Vector2(0,0)
borgor_pos = pygame.Vector2(0,0)
borgor_timer = random.randint(60,300)
is_borger_active = False

next_move_timer = 0
curr_direction = 3 # up down left right
queued_direction = None

# Background
bg_imgs_raw = [filename for filename in os.listdir("assets/bg")]
def load_bg_image(filename):
    img = pygame.image.load(os.path.join("assets/bg", filename)).convert_alpha()
    return img

bg_imgs = list()
for filename in bg_imgs_raw:
    bg_imgs.append(load_bg_image(filename))
curr_bg_ind = 0
next_bg_timer = 0
BG_COOLDOWN = 6

# JAISON
jaison_img = pygame.transform.scale_by(pygame.image.load(os.path.join("assets","jaison_front.png")).convert_alpha(), 0.25)
jaison_pos = pygame.Vector2(0,0)
JAISON_DEFAULT_SCALE = 0.1
JAISON_DEFAULT_ROT = 0
JAISON_MAX_TIMER = 30
jaison_timer = 0
is_jaison_active = False
jaison_frames = []
for t in range(JAISON_MAX_TIMER + 1):
    img = pygame.transform.rotate(jaison_img, 5*t + JAISON_DEFAULT_ROT)
    # img = pygame.transform.scale_by(img, 1.1*t*JAISON_DEFAULT_SCALE)
    img.set_alpha(int(255 - 255*(t+1)/JAISON_MAX_TIMER))
    jaison_frames.append(img)

# CLOCK
clock = pygame.time.Clock()
running = True
dt = 0
while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((0,0,0))

    next_bg_timer = max(next_bg_timer-1, 0)
    if next_bg_timer == 0:
        curr_bg_ind += 1
        if curr_bg_ind == len(bg_imgs):
            curr_bg_ind = 0
        next_bg_timer = BG_COOLDOWN

    time_to_invert = max(time_to_invert-1, 0)
    if time_to_invert == 0:
        time_to_invert = random.randint(60,300)
        is_inverted = not is_inverted
      
    next_open_timer = max(next_open_timer-1, 0)
    if next_open_timer == 0:
        next_open_timer = OPEN_ANIMATE_COOLDOWN
        open_state = 0 if open_state == 1 else 1

    # PHYSICS
    borgor_timer = max(borgor_timer-1, 0)
    if borgor_timer == 0 and not is_borger_active:
        borgor_pos = pygame.Vector2(CENTER[0]+random.randint(int(-screen.get_width()/2),int(screen.get_width()/2)), -100)
        is_borger_active = True
        borger_vel = pygame.Vector2(random.randint((-BORGOR_MAX_X_VEL), BORGOR_MAX_X_VEL), 0)
    if is_borger_active:
        borger_vel.y += GRAVITY_ACC * dt
        borgor_pos.x += borger_vel.x * dt
        borgor_pos.y = min(borgor_pos.y+(borger_vel.y*dt), screen.get_height()-100)

        if borgor_pos.x > screen.get_width() or borgor_pos.x < -100:
            is_borger_active = False
            borgor_timer = random.randint(60,300)
        elif borgor_pos.y >= screen.get_height()-100:
            if borger_vel.y < 5:
                is_borger_active = False
                borgor_timer = random.randint(60,300)
            else:
                borger_vel.y = -(borger_vel.y / 2)

    water_level = max(water_level-(WATER_DRAIN_RATE*dt),0)
    if water_level == 0:
        break

    next_move_timer = max(next_move_timer-1, 0)
    keys = pygame.key.get_pressed()
    if keys[pygame.K_w]:
        queued_direction = 0 if not is_inverted else 1
    elif keys[pygame.K_s]:
        queued_direction = 1 if not is_inverted else 0
    elif keys[pygame.K_a]:
        queued_direction = 2 if not is_inverted else 3
    elif keys[pygame.K_d]:
        queued_direction = 3 if not is_inverted else 2
    
    if next_move_timer == 0:
        if queued_direction is not None:
            curr_direction = queued_direction
            queued_direction = None
        next_move_timer = MOVE_COOLDOWN

    if curr_direction == 0:
        player_pos.y = max(player_pos.y-(VELOCITY * dt), 0)
    elif curr_direction == 1:
        player_pos.y = min(player_pos.y +(VELOCITY * dt), screen.get_height()-100)
    elif curr_direction == 2:
        player_pos.x = max(player_pos.x-(VELOCITY * dt), 0)
    elif curr_direction == 3:
        player_pos.x = min(player_pos.x +(VELOCITY * dt), screen.get_width()-100)

    if player_pos.distance_to(borgor_pos) < 80 and is_borger_active:
        water_level = min(water_level+WATER_GAIN_RATE, 100)
        is_borger_active = False
        is_jaison_active = True
        jaison_timer = 0
        jaison_pos = pygame.Vector2(borgor_pos.x-240,borgor_pos.y-135)
        borgor_timer = random.randint(60,300)

    screen.blit(bg_imgs[curr_bg_ind], pygame.Vector2(0, 0)) 
    # Water Level
    screen.blit(water_img, water_pos)
    pygame.draw.rect(screen, "blue", (water_pos.x+140, water_pos.y+170-(water_level*1.5), 10, water_level*1.5))

    if is_inverted:
        screen.blit(inverse_notif, text_rect)

    if is_borger_active:
        screen.blit(borgor_img, borgor_pos)
    # JAISON SPIN
    if is_jaison_active:
        jaison_timer += 1
        screen.blit(jaison_frames[jaison_timer], jaison_pos)
        if jaison_timer == JAISON_MAX_TIMER:
            is_jaison_active = False
            jaison_timer = 0
    screen.blit(limit_imgs[curr_direction][open_state], player_pos)


    # flip() the display to put your work on screen
    pygame.display.flip()

    # limits FPS to 60
    # dt is delta time in seconds since last frame, used for framerate-
    # independent physics.
    dt = clock.tick(FPS) / 1000
    total_time += dt

print(f"YOU DIED: you survived for {total_time:.2f} seconds")
pygame.quit()