import pygame, random, math
import pygame.freetype

pygame.init()
pygame.font.init()

def checkQuit(events):
    for event in events:
        if event.type == pygame.QUIT:
            return True
    return False

def displayRect(dimensions, colour, center=False):
    location = dimensions[:]
    if center == True:
        location[0] -= location[2]//2
        location[1] -= location[3]//2
    return pygame.draw.rect(dis, colour, location)

def displayMessage(msg, loc, colour="black", size=25, center=False):
    comicSans = pygame.freetype.SysFont('Consolas', size)
    text_surface, rect = comicSans.render(str(msg), colour)
    if center:
        text_rect = text_surface.get_rect(center=loc)
        return dis.blit(text_surface, text_rect)
    else:
        text_rect = text_surface.get_rect(topleft=loc)
        return dis.blit(text_surface, text_rect)

def loadImage(imageSrc):
    return pygame.image.load("./images/" + imageSrc)

def displayImage(imageVar, loc, scale=1, center=False):
    size = imageVar.get_size()
    width = size[0] * scale
    height = size[1] * scale
    imp = pygame.transform.scale(imageVar, (width, height))
    coord = list(loc)
    if center == True:
        coord[0] -= width//2
        coord[1] -= height//2
    return dis.blit(imp, coord)

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 600
dis = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Mr Waring's Sheep Chaser")
clock = pygame.time.Clock()

def checkKeys(pygame_keys, pygame_key, direction):
    if pygame_keys[pygame_key]:
        if direction >= 5:
            return 5
        else:
            return direction + 0.2
    else:
        return max(0, direction - 0.2)


# ///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////


# level info

numSheep = [100, 100, 200, 100]; scale = [1.3, 1.2, 1.4, 1.38]

def make_boxes(coords_list, lvl_index):
    s = scale[lvl_index]
    rendered = 650 * s / 5
    border   = 30  * s / 5
    interior = rendered - 2 * border
    boxes = []
    for fx, fy in coords_list:
        boxes.append((int(fx + border), int(fy + border),int(interior), int(interior)))
        return boxes
    
fenceCoords = [[(60, 280)],[(60, 230)],[(60, 250)],[(380, 310)]]
boxCoordinates = [make_boxes(fenceCoords[i], i) for i in range(4)]

# Images

quitBtn = loadImage("quit.png")
start = loadImage("start_button.png")
sheepDogImg = loadImage("SheepDog.png")
sheepImg = loadImage("Sheep.png")
fenceImg = loadImage("Fence.png")
wolf = loadImage("wolf.png")
backgrounds = {"Background": loadImage("grass.PNG"),"background1": loadImage("BG1.png"),"background2": loadImage("BG2.png"),"background3": loadImage("BG3.png"),"background4": loadImage("BG4.png")}
alphabet = {"S": loadImage("S.png"), "H": loadImage("H.png"), "E": loadImage("E.png"),"P": loadImage("P.png"), "D": loadImage("D.png"), "O": loadImage("O.png"), "G": loadImage("G.png")}
title = [[alphabet["S"], 320, -80],  [alphabet["H"], 380, -290], [alphabet["E"], 440, -393],[alphabet["E"], 500, -603], [alphabet["P"], 560, -820],[alphabet["D"], 380, -1040],[alphabet["O"], 440, -1240],[alphabet["G"], 510, -1428]]

# sheep ai logic (constants, velocities, randomly flee from dog on corners, flee in directions when in range)

FLEE_RADIUS   = 120 
FLEE_SPEED    = 10  
WANDER_SPEED  = 0.4 
SHEEP_RADIUS  = 18  

def init_sheep(level):
    sheep = []; count = numSheep[level - 1]
    for _ in range(count):
        x = random.randint(200, SCREEN_WIDTH - 80)
        y = random.randint(210, SCREEN_HEIGHT - 40)
        angle = random.uniform(0, 2 * math.pi)
        sheep.append({"x": x, "y": y, "vx": math.cos(angle) * WANDER_SPEED, "vy": math.sin(angle) * WANDER_SPEED, "penned": False})
    return sheep

def update_sheep(sheep_list, dog_x, dog_y, boxes):
    for i, s in enumerate(sheep_list):
        if s["penned"]:
            continue

        dx = s["x"] - dog_x; dy = s["y"] - dog_y
        dist = math.hypot(dx, dy) or 0.001

        if dist < FLEE_RADIUS:
            strength = FLEE_SPEED * (1 - dist / FLEE_RADIUS)
            s["vx"] += (dx / dist) * strength; s["vy"] += (dy / dist) * strength

        for j, other in enumerate(sheep_list):
            if i == j or other["penned"]:
                continue
            ox = s["x"] - other["x"]; oy = s["y"] - other["y"]; od = math.hypot(ox, oy) or 0.001
            if od < SHEEP_RADIUS * 2:
                push = (SHEEP_RADIUS * 2 - od) * 0.05
                s["vx"] += (ox / od) * push; s["vy"] += (oy / od) * push

        angle = random.uniform(0, 2 * math.pi)
        s["vx"] += math.cos(angle) * 0.05
        s["vy"] += math.sin(angle) * 0.05

        spd = math.hypot(s["vx"], s["vy"])
        max_spd = FLEE_SPEED if dist < FLEE_RADIUS else WANDER_SPEED
        if spd > max_spd:
            s["vx"] = s["vx"] / spd * max_spd; s["vy"] = s["vy"] / spd * max_spd

        s["vx"] *= 0.9; s["vy"] *= 0.9
        s["x"] += s["vx"]; s["y"] += s["vy"]

        WALL_MARGIN = 20
        Y_MIN = 210
        hit_left  = s["x"] < WALL_MARGIN
        hit_right = s["x"] > SCREEN_WIDTH  - WALL_MARGIN
        hit_top   = s["y"] < Y_MIN
        hit_bot   = s["y"] > SCREEN_HEIGHT - WALL_MARGIN

        s["x"] = max(WALL_MARGIN, min(SCREEN_WIDTH  - WALL_MARGIN, s["x"]))
        s["y"] = max(Y_MIN,       min(SCREEN_HEIGHT - WALL_MARGIN, s["y"]))

        in_corner = (hit_left or hit_right) and (hit_top or hit_bot)
        if in_corner and dist < FLEE_RADIUS:
            if hit_left  or hit_right: s["vx"] *= -1
            if hit_top   or hit_bot:   s["vy"] *= -1

        for bx, by, bw, bh in boxes:
            if bx < s["x"] < bx + bw and by < s["y"] < by + bh:
                s["penned"] = True
                s["x"] = bx + bw // 2 + random.randint(-20, 20)
                s["y"] = by + bh // 2 + random.randint(-20, 20)
                break

def count_penned(sheep_list):
    return sum(1 for s in sheep_list if s["penned"])

# game variables

frames = 0; state = "menu"; level = 1
Dx = SCREEN_WIDTH // 2; Dy = SCREEN_HEIGHT // 2
sheepList = init_sheep(level)
Dstart = pygame.Rect(0, 0, 0, 0); Dquit = pygame.Rect(0, 0, 0, 0)
win_timer = 0 

# start game loop

game_over = False
while not game_over:
    events = pygame.event.get()
    mouse_x, mouse_y = pygame.mouse.get_pos()
    game_over = checkQuit(events)
    dis.fill("green")
    frames += 1

    # menu screen
    
    if state == "menu":
        displayImage(backgrounds["Background"], (0, 0), 2.3)
        for x in range(len(title)):
            if x in [0, 1, 2, 3, 4] and title[x][2] <= 120: title[x][2] += 10
            if x in [5, 6, 7] and title[x][2] <= 210: title[x][2] += 10
            displayImage(title[x][0], (title[x][1], title[x][2]), center=True)
        if frames >= 190:
            Dstart = displayImage(start, (SCREEN_WIDTH // 2, 400), 0.7, center=True)
            Dquit = displayImage(quitBtn, (SCREEN_WIDTH // 2, 480), 0.8, center=True)

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and frames >= 190:
                if Dquit.collidepoint(mouse_x, mouse_y):
                    pygame.quit(); game_over = True
                if Dstart.collidepoint(mouse_x, mouse_y):
                    level = 1; sheepList = init_sheep(level); state = "game"

    #  main game
    
    if state == "game":
        boxes = boxCoordinates[level - 1]

        # display background and fences

        displayImage(backgrounds["background" + str(level)], (0, 0), scale[level - 1])
        for coord in fenceCoords[level - 1]: displayImage(fenceImg, coord, scale[level - 1] / 5)
        DOG_SIZE = 25; DOG_WALL_SLACK = 40
        Dx = max(DOG_SIZE - DOG_WALL_SLACK, min(SCREEN_WIDTH  - DOG_SIZE + DOG_WALL_SLACK, mouse_x))
        Dy = max(200, min(SCREEN_HEIGHT - DOG_SIZE + DOG_WALL_SLACK, mouse_y))
        update_sheep(sheepList, Dx, Dy, boxes)

        # draw sheep and dog

        for s in sheepList: displayImage(sheepImg, (s["x"], s["y"]), 0.6, center=True)
        displayImage(sheepDogImg, (Dx - 25, Dy - 25), 0.5)

        # screen message displays

        penned = count_penned(sheepList)
        total  = numSheep[level - 1]
        displayMessage(f"LEVEL: {level}", (10, 10), (200,50,100))
        displayMessage(f"Sheep penned: {penned}/{total}", (10, 40), (200,50,150))

        # win logic
        
        if penned == total:
            if win_timer == 0: win_timer = frames
            elapsed = frames - win_timer
            displayMessage("LEVEL COMPLETE!", (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30),(255, 255, 255), 45, center=True)
            if elapsed > 120:
                if level < len(numSheep): level += 1; sheepList = init_sheep(level); win_timer = 0
                else: state = "win"
        else: win_timer = 0 

    # final win screen 

    if state == "win":
        displayImage(backgrounds["Background"], (0, 0), 2.3)
        displayMessage("YOU WIN!", (SCREEN_WIDTH // 2, 220), (255, 220, 50), 80, center=True)
        displayMessage("All sheep penned", (SCREEN_WIDTH // 2, 320), (255, 255, 255), 30, center=True)
        Dquit = displayImage(quitBtn, (SCREEN_WIDTH // 2 + 80, 430), 0.8, center=True)
        Dstart = displayImage(start, (SCREEN_WIDTH // 2 - 80, 430), 0.7, center=True)

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if Dquit.collidepoint(mouse_x, mouse_y):
                    pygame.quit(); game_over = True
                if Dstart.collidepoint(mouse_x, mouse_y):
                    level = 1; sheepList = init_sheep(level); frames = 0
                    for t in title: t[2] = -abs(t[2]) 
                    state = "menu"

    # update screen
    
    clock.tick(60)
    pygame.display.update()
pygame.quit()