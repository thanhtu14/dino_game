import pygame
import random
import sys

# =============================================================================
# --- 1. KHỞI TẠO ---
# =============================================================================
pygame.init()
pygame.mixer.init() # ✅ KHỞI TẠO MIXER CHO ÂM THANH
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
# --- 2. CẤU HÌNH MẶC ĐỊNH ---
# =============================================================================
selected_character = 1
selected_map = 1

current_map_bg = None

BACKGROUND_COLORS = {
    1: WHITE,
    2: (245, 222, 179),
    3: (50, 50, 80)
}

# =============================================================================
# --- 2.5. TẢI TÀI NGUYÊN ÂM THANH ---
# =============================================================================

# ✅ TẢI NHẠC NỀN & HIỆU ỨNG ÂM THANH
try:
    # Nhạc nền - dùng pygame.mixer.music
    # Bạn cần file nhạc: assets/background_music.mp3
    pygame.mixer.music.load("assets/playgame.mp3") 
    
    # Hiệu ứng âm thanh - dùng pygame.mixer.Sound
    # Bạn cần file âm thanh: assets/jump_sound.wav
    JUMP_SOUND = pygame.mixer.Sound("assets/nhay.mp3")
    
    # Bạn cần file âm thanh: assets/hit_sound.wav
    HIT_SOUND = pygame.mixer.Sound("assets/vacham.mp3")
    
    # Điều chỉnh âm lượng (tùy chọn)
    JUMP_SOUND.set_volume(0.5)
    HIT_SOUND.set_volume(0.5)

except pygame.error as e:
    print(f"Lỗi tải file âm thanh: {e}")
    # Đảm bảo vẫn có biến dù không tải được
    JUMP_SOUND = None
    HIT_SOUND = None


# Hàm phát nhạc nền (lặp vô tận)
def play_background_music():
    if pygame.mixer.music.get_busy():
        return
    # -1 là lặp vô tận
    pygame.mixer.music.play(-1) 

# Hàm dừng nhạc nền
def stop_background_music():
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()

# =============================================================================
# --- 3. HÀM HỖ TRỢ --- (Giữ nguyên)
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
    img = pygame.image.load(path)
    img = img.convert_alpha()
    if img.get_alpha() is None:
        img.set_colorkey((255, 255, 255))
    if size:
        img = pygame.transform.scale(img, size)
    return img

# =============================================================================
# --- 4. CLASS BUTTON --- (Giữ nguyên)
# =============================================================================
class Button:
    def __init__(self, x, y, w, h, text, font, bg, fg, image_path=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.bg = bg
        self.fg = fg

        if image_path:
            self.image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (w, h))
        else:
            self.image = None

    def draw(self, surface):
        if self.image:
            surface.blit(self.image, self.rect)
        else:
            pygame.draw.rect(surface, self.bg, self.rect, border_radius=10)
        text_surf = self.font.render(self.text, True, self.fg)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

def create_back_button():
    return Button(20, 20, 90, 30, "Back", font, (150, 0, 0), WHITE)

# =============================================================================
# --- 5. TẢI NHÂN VẬT & BẢN ĐỒ --- (Giữ nguyên)
# =============================================================================
def load_character_assets(character_id):
    dino_width, dino_height = 100, 100
    duck_width, duck_height = int(dino_width * 1.2), int(dino_height * 0.7)
    run_imgs = []
    for i in range(1, 7):
        img = load_and_prep_image(f"assets/nhanvat{character_id}/{i}.png", (dino_width, dino_height))
        run_imgs.append(img)
    duck_imgs = []
    for i in range(7, 9):
        img = load_and_prep_image(f"assets/nhanvat{character_id}/{i}.png", (duck_width, duck_height))
        duck_imgs.append(img)
    return run_imgs, duck_imgs

def load_map_assets(map_id):
    if map_id == 1:
        obstacle_path = "obstacle1"
        fly_path = "fly1"
    elif map_id == 2:
        obstacle_path = "obstacle2"
        fly_path = "fly2"
    elif map_id == 3:
        obstacle_path = "obstacle3"
        fly_path = "fly3"
    elif map_id == 4:
        obstacle_path = "obstacle4"
        fly_path = "fly4"
    elif map_id == 5:
        obstacle_path = "obstacle5"
        fly_path = "fly5"
    else:
        obstacle_path = "obstacle6"
        fly_path = "fly6"

    obstacle_imgs = [
        load_and_prep_image(f"assets/{obstacle_path}/1.png", (50, 80)),
        load_and_prep_image(f"assets/{obstacle_path}/2.png", (100, 80)),
        load_and_prep_image(f"assets/{obstacle_path}/3.png", (100, 80)),
        load_and_prep_image(f"assets/{obstacle_path}/4.png", (100, 80)),
    ]
    fly_imgs = [
        load_and_prep_image(f"assets/{fly_path}/1.png", (70, 60)),
        load_and_prep_image(f"assets/{fly_path}/2.png", (70, 60)),
    ]
    return obstacle_imgs, fly_imgs

def load_background_map(map_id):
    if map_id == 1:
        return None
    else:
        path = f"assets/map{map_id}/map.png"
        bg_img = pygame.image.load(path).convert()
        bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))
        return bg_img


# =============================================================================
# --- 6. MÀN HÌNH MENU BẮT ĐẦU ---
# =============================================================================
def show_start_menu(high_score):
    # ✅ Chơi nhạc nền menu
    play_background_music()

    bg_image = pygame.image.load("assets/background.png").convert()
    bg_image = pygame.transform.scale(bg_image, (WIDTH, HEIGHT))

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

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if play_button.is_clicked(event.pos):
                    stop_background_music() # Dừng nhạc khi bắt đầu game
                    return "play"
                elif menu_button.is_clicked(event.pos):
                    return "menu"
                elif exit_button.is_clicked(event.pos):
                    pygame.quit()
                    sys.exit()

# =============================================================================
# --- 7. MENU LỰA CHỌN --- (Giữ nguyên)
# =============================================================================

def show_menu_options():
    button_width = 200
    button_height = 120
    y_pos = HEIGHT // 2

    char_button = Button(
        WIDTH//2 - button_width - 20,
        y_pos - button_height//2,
        button_width,
        button_height,
        "",
        font,
        (0, 100, 200),
        WHITE,
        "assets/nhanvat1/1.png"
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
        "assets/buttons/map.png"
    )

    while True:
        screen.fill(WHITE)
        draw_text("MENU", font, BLACK, screen, WIDTH//2, HEIGHT//4)

        char_button.draw(screen)
        map_button.draw(screen)

        back_button = create_back_button()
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

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_button.is_clicked(event.pos):
                    return
                elif char_button.is_clicked(event.pos):
                    show_character_select()
                    return
                elif map_button.is_clicked(event.pos):
                    show_map_select()
                    return

def show_post_game_menu():
    # Chơi nhạc nền menu (khi quay lại menu sau game over)
    play_background_music()

    button_width = 180
    button_height = 100
    gap = 30

    total_width = 3 * button_width + 2 * gap
    start_x = (WIDTH - total_width) // 2
    y_pos = HEIGHT // 2 - button_height // 2 + 40

    play_button = Button(start_x, y_pos, button_width, button_height, "", font, (0, 150, 0), WHITE, "assets/buttons/play_btn.png")
    char_button = Button(start_x + button_width + gap, y_pos, button_width, button_height, "", font, (0, 0, 200), WHITE, "assets/nhanvat1/1.png")
    map_button = Button(start_x + 2 * (button_width + gap), y_pos, button_width, button_height, "", font, (200, 150, 0), WHITE, "assets/buttons/map.png")

    while True:
        screen.fill(WHITE)

        draw_text("MENU", title_font, BLACK, screen, WIDTH//2, HEIGHT//4)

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

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if play_button.is_clicked(event.pos):
                    stop_background_music() # ✅ Dừng nhạc khi bắt đầu game
                    return "play"
                elif char_button.is_clicked(event.pos):
                    show_character_select(return_to_menu=True)
                elif map_button.is_clicked(event.pos):
                    show_map_select(return_to_menu=True)

def show_character_select(return_to_menu=False):
    global selected_character
    buttons = [
        Button(70, HEIGHT//4 - 40, 200, 150, "", font, (200,0,0), WHITE,"assets/nhanvat1/1.png"),
        Button(295, HEIGHT//4 - 40, 200, 150, "", font, (0,200,0), WHITE,"assets/nhanvat2/1.png"),
        Button(520, HEIGHT//4 - 40, 200, 150, "", font, (0,0,200), WHITE,"assets/nhanvat3/1.png"),
        Button(70, HEIGHT//2 + 40, 200, 150, "", font, (0,0,200), WHITE,"assets/nhanvat4/1.png"),
        Button(295, HEIGHT//2 + 40, 200, 150, "", font, (0,0,200), WHITE,"assets/nhanvat5/1.png"),


    ]
    while True:
        screen.fill(WHITE)
        draw_text("Chọn nhân vật", font, BLACK, screen, WIDTH//2, HEIGHT//12)
        for b in buttons:
            b.draw(screen)
            pygame.draw.rect(screen, (0, 0, 0), b, 3, border_radius=8)
        back_button = create_back_button()
        back_button.draw(screen)
        pygame.display.update()
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_button.is_clicked(event.pos):
                    return
                for i, b in enumerate(buttons, start=1):
                    if b.is_clicked(event.pos):
                        selected_character = i
                        return

def show_map_select(return_to_menu=False):
    global selected_map
    buttons = [
        Button(70, HEIGHT//4 -40, 200, 150, "", font, (255,255,255), BLACK,"assets/buttons/map.png"),
        Button(295, HEIGHT//4 -40, 200, 150, "", font, (255,255,255), BLACK,"assets/map2/map.png"),
        Button(520, HEIGHT//4 -40, 200, 150, "", font, (255,255,255), WHITE,"assets/map3/map.png"),
        Button(70, HEIGHT//2 +40, 200, 150, "", font, (255,255,255), WHITE,"assets/map4/map.png"),
        Button(295, HEIGHT//2 +40, 200, 150, "", font, (255,255,255), WHITE,"assets/map5/map.png"),
        Button(520, HEIGHT//2 +40, 200, 150, "", font, (255,255,255), WHITE,"assets/map6/map.png"),
    ]
    while True:
        screen.fill(WHITE)
        draw_text("Chọn bản đồ", font, BLACK, screen, WIDTH//2, HEIGHT//12)
        for b in buttons:
            b.draw(screen)
            pygame.draw.rect(screen, (0, 0, 0), b, 3, border_radius=8)
        back_button = create_back_button()
        back_button.draw(screen)
        pygame.display.update()
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_button.is_clicked(event.pos):
                    return
                for i, b in enumerate(buttons, start=1):
                    if b.is_clicked(event.pos):
                        selected_map = i
                        return

# =============================================================================
# --- 8. GAME CHÍNH ---
# =============================================================================
def main_game():

    global high_score

    # Tải tài nguyên theo lựa chọn
    dino_run_images, dino_duck_images = load_character_assets(selected_character)
    cactus_images, bird_images = load_map_assets(selected_map)

    # Tải ảnh nền map nếu có
    current_map_bg = load_background_map(selected_map)
    
    # Chơi nhạc nền game
    play_background_music() 

    # Thêm nút Menu trong game ở góc phải trên
    menu_in_game_button = Button(
        WIDTH - 110, 10, 100, 40, "Menu", font, (0, 100, 200), WHITE
    )

    # Thay đổi màu nền khi đạt các mốc điểm, Màu nền động (trắng lúc đầu, sẽ đổi xen kẽ)
    background_color = WHITE
    last_background_switch_score = 0

    # Đường chạy và mây
    track_img = pygame.image.load("assets/Other/Track.png").convert_alpha()
    track_img = pygame.transform.scale(track_img, (WIDTH, track_img.get_height()))

    track_x1 = 0
    track_x2 = WIDTH
    track_y = HEIGHT - track_img.get_height()
    
    cloud_list = []
    if selected_map == 1:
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
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            
            # Xử lý bấm nút menu trong game
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Không cho nhấn menu khi đang chơi
                pass

            if event.type == pygame.KEYDOWN:
                if (event.key == pygame.K_SPACE or event.key == pygame.K_UP) and not is_jumping:
                    is_jumping = True; velocity_y = -JUMP_HEIGHT
                    if JUMP_SOUND: # Phát âm thanh nhảy
                        JUMP_SOUND.play()
                elif event.key == pygame.K_DOWN:
                    if is_jumping:
                        duck_after_jump = True
                    else:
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

        # Vật cản (Giữ nguyên)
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

        for obs in obstacles:
            if obs not in scored_obstacles and obs['rect'].centerx < dino_rect.left:
                scored_obstacles.append(obs)
                score += 1
                if score % 5 == 0: game_speed += 0.5

                if score % 20 == 0 and score != last_background_switch_score:
                    if background_color == WHITE:
                        background_color = BLACK
                    else:
                        background_color = WHITE
                    last_background_switch_score = score
            

        # Va chạm
        if not is_ducking:
            head_hitbox = pygame.Rect(dino_rect.x + 50, dino_rect.y , 50, 40)
            body_hitbox = pygame.Rect(dino_rect.x +20 , dino_rect.y + 40, 50, 40)
            dino_hitboxes = [head_hitbox, body_hitbox]
        else:
            body_hitbox = pygame.Rect(dino_rect.x + 15, dino_rect.y + 15, 100, 30)
            legs_hitbox = pygame.Rect(dino_rect.x + 25, dino_rect.y + 50, 30, 20)
            dino_hitboxes = [body_hitbox, legs_hitbox]

        collision = False
        for obstacle in obstacles:
            obstacle_hitbox = obstacle['rect'].inflate(-20, -20)
            for hitbox in dino_hitboxes:
                if hitbox.colliderect(obstacle_hitbox):
                    collision = True
                    break
            if collision:
                break

        if collision:
            if HIT_SOUND: # Phát âm thanh va chạm
                HIT_SOUND.play() 
                
            stop_background_music() # Dừng nhạc game khi thua
            
            if score > high_score:
                high_score = score

            draw_text("GAME OVER", font, (200, 0, 0), screen, WIDTH//2, HEIGHT//2 - 30)
            pygame.display.update()

            waiting = True
            while waiting:
                for e in pygame.event.get():
                    if e.type == pygame.QUIT:
                        pygame.quit(); sys.exit()
                    if e.type == pygame.KEYDOWN:
                        if e.key in (pygame.K_UP, pygame.K_DOWN):
                            return main_game()
                    elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                        if menu_in_game_button.is_clicked(e.pos):
                            action = show_post_game_menu()
                            if action == "play":
                                return main_game()


        # Vẽ (Giữ nguyên)
        if current_map_bg:
            screen.blit(current_map_bg, (0, 0))
        else:
            screen.fill(background_color)

        # Animation của nhân vật
        frame_counter = (frame_counter + 1) % animation_speed
        if frame_counter == 0:
            current_frame = (current_frame + 1) % len(current_images)

        # Vẽ nhân vật
        screen.blit(current_images[current_frame], dino_rect)

        # Debug: Vẽ hitbox để kiểm tra va chạm
        # for hitbox in dino_hitboxes:
        #     pygame.draw.rect(screen, (0, 255, 0), hitbox, 2)
        
        for obstacle in obstacles:
            obstacle_hitbox = obstacle['rect'].inflate(-20, -20)
           # pygame.draw.rect(screen, (255, 0, 0), obstacle_hitbox, 2)

        # Vẽ đường chạy và mây
        track_x1 -= game_speed
        track_x2 -= game_speed

        if track_x1 + WIDTH < 0:
            track_x1 = track_x2 + WIDTH
        if track_x2 + WIDTH < 0:
            track_x2 = track_x1 + WIDTH

        screen.blit(track_img, (track_x1, track_y))
        screen.blit(track_img, (track_x2, track_y))

        if selected_map == 1:
            for cloud in cloud_list:
                cloud['x'] -= 1
                if cloud['x'] < -cloud_img.get_width():
                    cloud['x'] = WIDTH + random.randint(50, 200)
                    cloud['y'] = random.randint(50, 150)
                screen.blit(cloud_img, (cloud['x'], cloud['y']))


        for obs in obstacles:
            if obs['type'] == 'cactus':
                screen.blit(obs['image'], obs['rect'])
            else:
                obs['anim_timer'] += 1
                if obs['anim_timer'] >= BIRD_ANIM_SPEED:
                    obs['anim_timer'] = 0
                    obs['frame_index'] = (obs['frame_index'] + 1) % len(bird_images)
                screen.blit(bird_images[obs['frame_index']], obs['rect'])

        # Đổi màu chữ theo nền
        score_text_color = WHITE if background_color == BLACK else BLACK

        draw_text(f"High Score: {high_score}", font, score_text_color, screen, 10, 10, center=False)
        draw_text(f"Score: {score}", font, score_text_color, screen, 10, 40, center=False)

        menu_in_game_button.draw(screen)

        pygame.display.update()    

# =============================================================================
# --- 9. LUỒNG CHƯƠNG TRÌNH ---
# =============================================================================
if __name__ == "__main__":
    high_score = 0
    while True:
        action = show_start_menu(high_score)
        if action == "menu":
            show_menu_options()
            continue

        final_score = main_game()
        if final_score is not None and final_score > high_score:
            high_score = final_score