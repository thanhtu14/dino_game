import pygame
import random
import sys
import asyncio 

# =============================================================================
# --- 1. KHỞI TẠO ---
# =============================================================================
pygame.init()
pygame.mixer.init()
WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dino Swords")
clock = pygame.time.Clock()
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

try:
    font = pygame.font.SysFont("consolas", 30)
    title_font = pygame.font.SysFont("consolas", 60, bold=True)
except pygame.error:
    font = pygame.font.SysFont(None, 36)
    title_font = pygame.font.SysFont(None, 60, bold=True)


# =============================================================================
# --- 2. CẤU HÌNH MẶC ĐỊNH  ---
# =============================================================================

# Khai báo biến TOÀN CỤC MỚI, ban đầu là None
JUMP_SOUND = None
HIT_SOUND = None
high_score = 0 
selected_character = 1 # Cần khai báo
selected_map = 1       # Cần khai báo
current_map_bg = None  # Cần khai báo

BACKGROUND_COLORS = { 
    1: WHITE, 
    2: (10, 10, 30),  # Ví dụ màu tối cho map 2
    # Thêm các map khác nếu cần...
}

async def load_audio_assets():
    """Tải và gán hiệu ứng âm thanh một cách bất đồng bộ."""
    global JUMP_SOUND, HIT_SOUND
    
    # TẢI NHẠC NỀN
    try:
        pygame.mixer.music.load("assets/playgame.mp3") 
    except pygame.error as e:
        print(f"Lỗi tải nhạc nền: {e}")

    # TẢI HIỆU ỨNG ÂM THANH SỬ DỤNG pygame.mixer.Sound
    try:
        # Sử dụng asyncio.sleep(0) là cách an toàn để đảm bảo tải xong trong môi trường web
        JUMP_SOUND = pygame.mixer.Sound("assets/nhay.mp3")
        await asyncio.sleep(0) 
        HIT_SOUND = pygame.mixer.Sound("assets/vacham.mp3")
        await asyncio.sleep(0) 
        
        # Điều chỉnh âm lượng (tùy chọn)
        JUMP_SOUND.set_volume(0.5)
        HIT_SOUND.set_volume(0.5)
        
    except pygame.error as e:
        print(f"Lỗi tải file hiệu ứng âm thanh: {e}")
        JUMP_SOUND = None
        HIT_SOUND = None

# Hàm phát nhạc nền (giữ nguyên)
def play_background_music():
    if pygame.mixer.music.get_busy():
        return
    try:
        pygame.mixer.music.play(-1) 
    except pygame.error as e:
        print(f"Lỗi phát nhạc nền: {e}")

# Hàm dừng nhạc nền (giữ nguyên)
def stop_background_music():
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()

# =============================================================================
# --- 3. HÀM HỖ TRỢ & CLASS BUTTON ---
# =============================================================================

def draw_text(text, font, color, surface, x, y, center=True):
    textobj = font.render(text, 1, color)
    textrect = textobj.get_rect()
    if center:
        textrect.center = (x, y)
    else:
        textrect.topleft = (x, y)
    surface.blit(textobj, textrect)

def load_and_prep_image(path, size=None):
    try:
        img = pygame.image.load(path)
        img = img.convert_alpha()
        if size:
            img = pygame.transform.scale(img, size)
        return img
    except pygame.error as e:
        return pygame.Surface((50, 50)) 

class Button:
    def __init__(self, x, y, w, h, text, font, bg, fg, image_path=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.bg = bg
        self.fg = fg
        self.image = load_and_prep_image(image_path, (w, h)) if image_path else None

    def draw(self, surface):
        if self.image and self.image.get_width() > 1: 
            surface.blit(self.image, self.rect)
        else:
            pygame.draw.rect(surface, self.bg, self.rect, border_radius=10)
            
        if self.text:
            text_surf = self.font.render(self.text, True, self.fg)
            text_rect = text_surf.get_rect(center=self.rect.center)
            surface.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

def create_back_button():
    return Button(20, 20, 90, 30, "Back", font, (150, 0, 0), WHITE)

def load_character_assets(character_id):
    dino_width, dino_height = 100, 100
    duck_width, duck_height = int(dino_width * 1.2), int(dino_height * 0.7)
    run_imgs, duck_imgs = [], []
    for i in range(1, 7): run_imgs.append(load_and_prep_image(f"assets/nhanvat{character_id}/{i}.png", (dino_width, dino_height)))
    for i in range(7, 9): duck_imgs.append(load_and_prep_image(f"assets/nhanvat{character_id}/{i}.png", (duck_width, duck_height)))
    return run_imgs, duck_imgs

def load_map_assets(map_id):
    obstacle_imgs, fly_imgs = [], []
    try:
        obstacle_path, fly_path = f"obstacle{map_id}", f"fly{map_id}"
        for i in range(1, 5): obstacle_imgs.append(load_and_prep_image(f"assets/{obstacle_path}/{i}.png", (50, 80) if i < 2 else (100, 80)))
        for i in range(1, 3): fly_imgs.append(load_and_prep_image(f"assets/{fly_path}/{i}.png", (70, 60)))
    except Exception:
        obstacle_imgs = [pygame.Surface((50, 80))] * 4
        fly_imgs = [pygame.Surface((70, 60))] * 2
    return obstacle_imgs, fly_imgs

def load_background_map(map_id):
    if map_id == 1: return None
    try:
        path = f"assets/map{map_id}/map.png"
        bg_img = pygame.image.load(path).convert()
        bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))
        return bg_img
    except pygame.error: return None 


# =============================================================================
# --- 4. CÁC HÀM MENU  ---
# =============================================================================

async def show_start_menu(high_score):
    play_background_music()
    bg_image = load_and_prep_image("assets/background.png", (WIDTH, HEIGHT))

    button_width = 180
    button_height = 100
    gap = 30
    total_width = 3 * button_width + 2 * gap
    start_x = (WIDTH - total_width) // 2
    y_pos = HEIGHT // 2 - button_height // 2 + 40

    play_button = Button(start_x, y_pos, button_width, button_height, "", font, (0, 150, 0), WHITE, "assets/buttons/play_btn.png")
    menu_button = Button(start_x + button_width + gap, y_pos, button_width, button_height, "", font, (0, 0, 200), WHITE, "assets/buttons/menu_btn.png")
    exit_button = Button(start_x + 2 * (button_width + gap), y_pos, button_width, button_height, "", font, (200, 0, 0), WHITE, "assets/buttons/exit_btn.png")


    while True:
        screen.blit(bg_image, (0, 0))

        draw_text(f"High Score: {high_score}", font, BLACK, screen, WIDTH - 10, 10, center=False)
        title_text = "DINO GAME"
        shadow_color = (50, 50, 50)
        text_color = (255, 215, 0)
        x, y = WIDTH//2, HEIGHT//4

        text_shadow = title_font.render(title_text, True, shadow_color)
        shadow_rect = text_shadow.get_rect(center=(x+3, y+3))
        screen.blit(text_shadow, shadow_rect)

        text_surface = title_font.render(title_text, True, text_color)
        text_rect = text_surface.get_rect(center=(x, y))
        screen.blit(text_surface, text_rect)

        play_button.draw(screen)
        menu_button.draw(screen)
        exit_button.draw(screen)

        pygame.display.update()
        clock.tick(FPS)
        await asyncio.sleep(0) 

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit" 
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if play_button.is_clicked(event.pos):
                    stop_background_music()
                    return "play"
                elif menu_button.is_clicked(event.pos):
                    return "menu"
                elif exit_button.is_clicked(event.pos):
                    return "exit"

async def show_menu_options():
    global selected_character, selected_map
    button_width = 200
    button_height = 120
    y_pos = HEIGHT // 2

    char_preview_img_path = f"assets/nhanvat{selected_character}/1.png"
    map_preview_img_path = f"assets/map{selected_map}/map.png" if selected_map > 1 else "assets/buttons/map.png"

    char_button = Button(
        WIDTH//2 - button_width - 20,
        y_pos - button_height//2,
        button_width,
        button_height,
        "",
        font,
        (0, 100, 200),
        WHITE,
        char_preview_img_path 
    )
    
    map_button = Button(
        WIDTH//2 + 20,
        y_pos - button_height//2,
        button_width,
        button_height,
        "",
        font,
        (150, 100, 0),
        WHITE,
        map_preview_img_path
    )
    
    back_button = create_back_button()

    while True:
        screen.fill(WHITE)
        draw_text("MENU LỰA CHỌN", title_font, BLACK, screen, WIDTH//2, HEIGHT//6)

        char_button.image = load_and_prep_image(f"assets/nhanvat{selected_character}/1.png", (button_width, button_height))
        map_button.image = load_and_prep_image(f"assets/map{selected_map}/map.png" if selected_map > 1 else "assets/buttons/map.png", (button_width, button_height))

        char_button.draw(screen)
        map_button.draw(screen)
        back_button.draw(screen)

        pygame.draw.rect(screen, (0, 0, 0), char_button.rect, 3, border_radius=8)
        pygame.draw.rect(screen, (0, 0, 0), map_button.rect, 3, border_radius=8)

        label_font = pygame.font.Font(None, 36)
        
        nv_text = label_font.render("Character", True, (0, 0, 0))
        nv_rect = nv_text.get_rect(center=(char_button.rect.centerx, char_button.rect.bottom + 25))
        screen.blit(nv_text, nv_rect)

        map_text = label_font.render("Map", True, (0, 0, 0))
        map_rect = map_text.get_rect(center=(map_button.rect.centerx, map_button.rect.bottom + 25))
        screen.blit(map_text, map_rect)

        pygame.display.update()
        clock.tick(FPS)
        await asyncio.sleep(0) 

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit" 
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_button.is_clicked(event.pos):
                    return "start_menu" 
                elif char_button.is_clicked(event.pos):
                    await show_character_select()
                elif map_button.is_clicked(event.pos):
                    await show_map_select()

async def show_post_game_menu():
    global selected_character, selected_map
    
    play_background_music()

    button_width = 180
    button_height = 100
    gap = 30

    total_width = 3 * button_width + 2 * gap
    start_x = (WIDTH - total_width) // 2
    y_pos = HEIGHT // 2 - button_height // 2 + 40

    char_preview_img_path = f"assets/nhanvat{selected_character}/1.png"
    map_preview_img_path = f"assets/map{selected_map}/map.png" if selected_map > 1 else "assets/buttons/map.png"

    play_button = Button(start_x, y_pos, button_width, button_height, "", font, (0, 150, 0), WHITE, "assets/buttons/play_btn.png")
    char_button = Button(start_x + button_width + gap, y_pos, button_width, button_height, "", font, (0, 0, 200), WHITE, char_preview_img_path)
    map_button = Button(start_x + 2 * (button_width + gap), y_pos, button_width, button_height, "", font, (200, 150, 0), WHITE, map_preview_img_path)

    while True:
        screen.fill(WHITE)

        draw_text("GAME OVER", title_font, (200, 0, 0), screen, WIDTH//2, HEIGHT//6)
        draw_text(f"High Score: {high_score}", font, BLACK, screen, WIDTH//2, HEIGHT//4)

        char_button.image = load_and_prep_image(f"assets/nhanvat{selected_character}/1.png", (button_width, button_height))
        map_button.image = load_and_prep_image(f"assets/map{selected_map}/map.png" if selected_map > 1 else "assets/buttons/map.png", (button_width, button_height))

        play_button.draw(screen)
        char_button.draw(screen)
        map_button.draw(screen)

        pygame.draw.rect(screen, (0, 0, 0), char_button.rect, 3, border_radius=8)
        pygame.draw.rect(screen, (0, 0, 0), map_button.rect, 3, border_radius=8)

        label_font = pygame.font.Font(None, 36)
        
        nv_text = label_font.render("Character", True, (0, 0, 0))
        nv_rect = nv_text.get_rect(center=(char_button.rect.centerx, char_button.rect.bottom + 25))
        screen.blit(nv_text, nv_rect)

        map_text = label_font.render("Map", True, (0, 0, 0))
        map_rect = map_text.get_rect(center=(map_button.rect.centerx, map_button.rect.bottom + 25))
        screen.blit(map_text, map_rect)

        pygame.display.update()
        clock.tick(FPS)
        await asyncio.sleep(0) 

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if play_button.is_clicked(event.pos):
                    stop_background_music()
                    # Trả về giá trị mới: vào thẳng game
                    return "post_game_play" 
                elif char_button.is_clicked(event.pos):
                    await show_character_select()
                elif map_button.is_clicked(event.pos):
                    await show_map_select()

async def show_character_select():
    global selected_character
    
    buttons = []
    positions = [
        (70, HEIGHT//4 - 40), (295, HEIGHT//4 - 40), (520, HEIGHT//4 - 40),
        (70, HEIGHT//2 + 40), (295, HEIGHT//2 + 40), 
    ]
    
    for i, (x, y) in enumerate(positions, start=1):
        if i <= 5: 
             button = Button(x, y, 200, 150, "", font, (0,0,0), WHITE, f"assets/nhanvat{i}/1.png")
             buttons.append(button)

    back_button = create_back_button()

    while True:
        screen.fill(WHITE)
        draw_text("Chọn nhân vật", title_font, BLACK, screen, WIDTH//2, HEIGHT//12)
        
        for i, b in enumerate(buttons, start=1):
            b.draw(screen)
            if i == selected_character:
                pygame.draw.rect(screen, (200, 0, 0), b.rect, 5, border_radius=8)
            else:
                pygame.draw.rect(screen, (0, 0, 0), b.rect, 3, border_radius=8)
                
        back_button.draw(screen)
        
        pygame.display.update()
        clock.tick(FPS)
        await asyncio.sleep(0) 

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_button.is_clicked(event.pos):
                    return 
                for i, b in enumerate(buttons, start=1):
                    if b.is_clicked(event.pos):
                        selected_character = i
                        return 

async def show_map_select():
    global selected_map
    
    buttons = []
    positions = [
        (70, HEIGHT//4 - 40), (295, HEIGHT//4 - 40), (520, HEIGHT//4 - 40),
        (70, HEIGHT//2 + 40), (295, HEIGHT//2 + 40), (520, HEIGHT//2 + 40),
    ]
    
    for i, (x, y) in enumerate(positions, start=1):
        img_path = f"assets/map{i}/map.png" if i > 1 else "assets/buttons/map.png"
        button = Button(x, y, 200, 150, f"Map {i}", font, (255,255,255), BLACK, img_path)
        buttons.append(button)

    back_button = create_back_button()

    while True:
        screen.fill(WHITE)
        draw_text("Chọn bản đồ", title_font, BLACK, screen, WIDTH//2, HEIGHT//12)
        
        for i, b in enumerate(buttons, start=1):
            b.draw(screen)
            if i == selected_map:
                pygame.draw.rect(screen, (200, 0, 0), b.rect, 5, border_radius=8)
            else:
                pygame.draw.rect(screen, (0, 0, 0), b.rect, 3, border_radius=8)
                
        back_button.draw(screen)
        
        pygame.display.update()
        clock.tick(FPS)
        await asyncio.sleep(0) 

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_button.is_clicked(event.pos):
                    return 
                for i, b in enumerate(buttons, start=1):
                    if b.is_clicked(event.pos):
                        selected_map = i
                        return 

# =============================================================================
# --- 5. GAME CHÍNH (ĐÃ SỬA: CHỈ CHO PHÉP BẤM MENU KHI GAME OVER) ---
# =============================================================================
async def main_game(): 
    global high_score, selected_character, selected_map, current_map_bg 

    dino_run_images, dino_duck_images = load_character_assets(selected_character)
    cactus_images, bird_images = load_map_assets(selected_map)
    current_map_bg = load_background_map(selected_map)
    
    play_background_music() 

    # Nút menu/chơi lại
    menu_in_game_button = Button(
        WIDTH - 110, 10, 100, 40, "Menu", font, (0, 100, 200), WHITE
    )
    
    # ... (Khởi tạo biến game) ...
    background_color = BACKGROUND_COLORS.get(selected_map, WHITE) 
    last_background_switch_score = 0
    # ... (Khởi tạo track, cloud, ground_level, dino, v.v.) ...
    track_img = pygame.image.load("assets/Other/Track.png").convert_alpha()
    track_img = pygame.transform.scale(track_img, (WIDTH, track_img.get_height()))
    track_x1 = 0
    track_x2 = WIDTH
    track_y = HEIGHT - track_img.get_height()
    cloud_list = []
    if selected_map == 1 and not current_map_bg: 
        cloud_img = pygame.image.load("assets/Other/Cloud.png").convert_alpha()
        for _ in range(3):
            x = random.randint(0, WIDTH)
            y = random.randint(50, 150)
            cloud_list.append({'x': x, 'y': y})

    ground_level = HEIGHT - 15
    dino_rect = pygame.Rect(50, ground_level - 100, 100, 100)
    dino_float_y = float(dino_rect.y)
    current_images, current_frame, frame_counter = dino_run_images, 0, 0
    animation_speed = 4
    is_jumping, is_ducking, duck_after_jump = False, False, False
    velocity_y, JUMP_HEIGHT, GRAVITY = 0, 17, 0.9
    score, game_speed, spawn_timer = 0, 8.0, 0
    obstacles, scored_obstacles = [], []
    BIRD_ANIM_SPEED = 10

    while True:
        clock.tick(FPS)
        
        # --- Xử lý sự kiện ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "exit" 
            
            if event.type == pygame.KEYDOWN:
                if (event.key == pygame.K_SPACE or event.key == pygame.K_UP) and not is_jumping:
                    is_jumping = True; velocity_y = -JUMP_HEIGHT
                    if JUMP_SOUND: JUMP_SOUND.play()
                elif event.key == pygame.K_DOWN:
                    if is_jumping:
                        duck_after_jump = True
                    elif not is_ducking:
                        is_ducking = True
                        current_images = dino_duck_images
                        current_frame = 0
                        frame_counter = 0
                        dino_rect.height = dino_duck_images[0].get_height()
                        dino_rect.y = ground_level - dino_rect.height

            if event.type == pygame.KEYUP and event.key == pygame.K_DOWN:
                duck_after_jump = False
                if is_ducking:
                    is_ducking = False
                    current_images = dino_run_images
                    current_frame = 0
                    frame_counter = 0
                    dino_rect.height = dino_run_images[0].get_height()
                    dino_rect.y = ground_level - dino_rect.height
        
        # (Xử lý nhảy, vật cản, tính điểm, va chạm)
        
        # Nhảy
        if is_jumping:
            dino_float_y += velocity_y
            velocity_y += GRAVITY
            dino_rect.y = int(dino_float_y)
            if dino_rect.y >= ground_level - dino_rect.height:
                dino_rect.y = ground_level - dino_rect.height
                is_jumping = False
                dino_float_y = float(dino_rect.y)
                if duck_after_jump:
                    is_ducking = True
                    current_images = dino_duck_images
                    current_frame = 0
                    frame_counter = 0
                    dino_rect.height = dino_duck_images[0].get_height()
                    dino_rect.y = ground_level - dino_rect.height
                    duck_after_jump = False
                else:
                    is_ducking = False
                    current_images = dino_run_images
                    current_frame = 0
                    frame_counter = 0
                    dino_rect.height = dino_run_images[0].get_height()
                    dino_rect.y = ground_level - dino_rect.height


        # Vật cản
        spawn_timer += 1
        if not obstacles or (spawn_timer > 30 and WIDTH - obstacles[-1]['rect'].right > random.randint(450, 700)):
            spawn_timer = 0
            if random.choice(["cactus", "bird"]) == "cactus":
                img = random.choice(cactus_images)
                rect = img.get_rect(bottomleft=(WIDTH, ground_level))
                obstacles.append({'type':'cactus','image':img,'rect':rect,'float_x':float(rect.x)})
            else:
                rect = bird_images[0].get_rect()
                rect.bottomleft = (WIDTH, random.choice([ground_level-25, ground_level-40, ground_level-80]))
                obstacles.append({'type':'bird','rect':rect,'float_x':float(rect.x),'frame_index':0,'anim_timer':0})

        for obs in obstacles:
            obs['float_x'] -= game_speed
            obs['rect'].x = int(obs['float_x'])
        obstacles = [o for o in obstacles if o['rect'].right > 0]

        # Tính điểm và tăng tốc
        for obs in obstacles:
            if obs not in scored_obstacles and obs['rect'].centerx < dino_rect.left:
                scored_obstacles.append(obs)
                score += 1
                if score % 5 == 0: game_speed += 0.5

                if selected_map == 1 and score % 20 == 0 and score != last_background_switch_score:
                    if background_color == WHITE:
                        background_color = BLACK
                    else:
                        background_color = WHITE
                    last_background_switch_score = score
            

        # Va chạm
        if not is_ducking:
            head_hitbox = pygame.Rect(dino_rect.x + 50, dino_rect.y , 40, 40)
            body_hitbox = pygame.Rect(dino_rect.x +20 , dino_rect.y + 40, 50, 40)
            dino_hitboxes = [head_hitbox, body_hitbox]
        else:
            body_hitbox = pygame.Rect(dino_rect.x + 15, dino_rect.y + 15, 80, 25)
            legs_hitbox = pygame.Rect(dino_rect.x + 25, dino_rect.y + 40, 30, 20)
            dino_hitboxes = [body_hitbox, legs_hitbox]

        collision = False
        for obstacle in obstacles:
            obstacle_hitbox = obstacle['rect'].inflate(-10, -10) 
            for hitbox in dino_hitboxes:
                if hitbox.colliderect(obstacle_hitbox):
                    collision = True
                    break
            if collision:
                break
        
        # --- Xử lý Game Over/Restart (Đã Sửa) ---
        if collision:
            if HIT_SOUND: HIT_SOUND.play() 
            stop_background_music()
            
            if score > high_score: high_score = score

            # Vòng lặp chờ xử lý game over/menu
            waiting = True
            while waiting:
                screen.fill((200, 200, 200)) 
                draw_text("GAME OVER", title_font, (200, 0, 0), screen, WIDTH//2, HEIGHT//2 - 60)
                draw_text(f"Score: {score}", font, BLACK, screen, WIDTH//2, HEIGHT//2)
                draw_text("Press UP/DOWN/SPACE to Restart or Click Menu", font, BLACK, screen, WIDTH//2, HEIGHT//2 + 50)
                
                # CHỈ VẼ NÚT MENU VÀ XỬ LÝ CLICK NÚT MENU TẠI ĐÂY!
                menu_in_game_button.draw(screen) 
                
                pygame.display.update()
                clock.tick(FPS)
                await asyncio.sleep(0) 

                for e in pygame.event.get():
                    if e.type == pygame.QUIT: return "exit"
                    
                    if e.type == pygame.KEYDOWN:
                        if e.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_SPACE):
                            return score # Bấm phím: CHƠI LẠI NGAY LẬP TỨC
                        
                    elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                        # XỬ LÝ CLICK NÚT MENU KHI GAME OVER
                        if menu_in_game_button.is_clicked(e.pos): 
                            action = await show_post_game_menu() 
                            if action == "post_game_play": 
                                return score 
                            elif action == "exit":
                                return "exit" 
            return score # Lỗi phòng hờ

        # --- Vẽ (Giữ nguyên) ---
        if current_map_bg: screen.blit(current_map_bg, (0, 0))
        else: screen.fill(background_color)

        if not is_jumping: 
            current_images = dino_duck_images if is_ducking else dino_run_images
            frame_counter = (frame_counter + 1) % animation_speed
            if frame_counter == 0: current_frame = (current_frame + 1) % len(current_images)
        else:
            current_images = dino_run_images 
            current_frame = 0 

        screen.blit(current_images[current_frame], dino_rect)

        # Di chuyển đường chạy
        track_x1 -= game_speed
        track_x2 -= game_speed
        if track_x1 + WIDTH < 0: track_x1 = track_x2 + WIDTH
        if track_x2 + WIDTH < 0: track_x2 = track_x1 + WIDTH

        screen.blit(track_img, (track_x1, track_y))
        screen.blit(track_img, (track_x2, track_y))

        # Vẽ mây
        if selected_map == 1 and not current_map_bg:
            for cloud in cloud_list:
                cloud['x'] -= 1
                if cloud['x'] < -cloud_img.get_width():
                    cloud['x'] = WIDTH + random.randint(50, 200)
                    cloud['y'] = random.randint(50, 150)
                screen.blit(cloud_img, (cloud['x'], cloud['y']))

        # Vẽ vật cản
        for obs in obstacles:
            if obs['type'] == 'cactus':
                screen.blit(obs['image'], obs['rect'])
            else:
                obs['anim_timer'] += 1
                if obs['anim_timer'] >= BIRD_ANIM_SPEED:
                    obs['anim_timer'] = 0
                    obs['frame_index'] = (obs['frame_index'] + 1) % len(bird_images)
                screen.blit(bird_images[obs['frame_index']], obs['rect'])

        if selected_map == 1 and not current_map_bg: score_text_color = WHITE if background_color == BLACK else BLACK
        else: score_text_color = BLACK 

        draw_text(f"High Score: {high_score}", font, score_text_color, screen, 10, 10, center=False)
        draw_text(f"Score: {score}", font, score_text_color, screen, 10, 40, center=False)

        # Vẫn vẽ nút Menu ở đây, nhưng không xử lý click ở đây.
        menu_in_game_button.draw(screen) 

        pygame.display.update()
        await asyncio.sleep(0) 
        
        
# =============================================================================
# --- 6. LUỒNG CHƯƠNG TRÌNH CHÍNH BẤT ĐỒNG BỘ (ĐÃ SỬA) ---
# =============================================================================
async def main(): 
    global high_score
    
    # !!! BƯỚC QUAN TRỌNG: Đảm bảo âm thanh đã tải trước khi bắt đầu !!!
    await load_audio_assets() 
    
    current_action = "start_menu"

    while True:
        if current_action == "start_menu":
            action = await show_start_menu(high_score) 

            if action == "exit":
                break
            elif action == "menu":
                menu_action = await show_menu_options()
                if menu_action == "exit":
                    break
                # Nếu menu_action == "start_menu" (Bấm Back), vẫn ở lại start_menu
                current_action = menu_action 
            elif action == "play":
                current_action = "play_game"

        elif current_action == "play_game":
            final_result = await main_game() 
            
            if final_result == "exit":
                break
            
            # Nếu main_game() trả về điểm (là một số int)
            if isinstance(final_result, int):
                # Cập nhật điểm cao
                if final_result > high_score:
                    high_score = final_result
                
                # Quan trọng: GIỮ current_action là "play_game"
                # Điều này khiến vòng lặp lặp lại, gọi main_game() ngay lập tức,
                # Bỏ qua show_start_menu().
                current_action = "play_game" 
            
            # Nếu muốn quay lại menu chính sau gameover, dùng:
            # else:
            #     current_action = "start_menu" 

    pygame.quit()
    raise SystemExit
    
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError:
        asyncio.get_event_loop().run_until_complete(main())
    except SystemExit:
        pass