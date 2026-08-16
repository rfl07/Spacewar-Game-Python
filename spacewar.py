import pygame
import random
import math
import array

# 1. PRE-INIT AUDIO
pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()
pygame.mixer.init()

# Konfigurasi Layar
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Spacewar - Dibuat Dengan Hati❤️")

# Palette Warna (RGB)
BG_DARK = (8, 10, 24)
CYAN_GLOW = (0, 240, 255)
CYAN_DARK = (0, 110, 140)
NEON_RED = (255, 45, 85)
NEON_GREEN = (57, 255, 20)
NEON_YELLOW = (255, 230, 0)
NEON_ORANGE = (255, 120, 0)
PURPLE_BOSS = (180, 0, 255)
BLUE_SHIELD = (0, 170, 255)
MAGENTA_TRIPLE = (255, 0, 180)
GRAY_LOCKED = (60, 70, 90)
TEXT_LOCKED = (120, 130, 150)
WHITE = (255, 255, 255)

# --- SINTESIS EFEK SUARA ---
def create_laser_sound():
    sample_rate = 22050
    duration = 0.08
    n_samples = int(sample_rate * duration)
    buf = array.array('h')
    for i in range(n_samples):
        freq = 1200 - (i / n_samples) * 800
        t = i / sample_rate
        val = int(22000 * math.sin(2 * math.pi * freq * t))
        buf.append(val)
    return pygame.mixer.Sound(buffer=buf)

def create_explosion_sound():
    sample_rate = 22050
    duration = 0.22
    n_samples = int(sample_rate * duration)
    buf = array.array('h')
    for i in range(n_samples):
        decay = (1.0 - (i / n_samples)) ** 2
        noise = random.randint(-22000, 22000)
        buf.append(int(noise * decay))
    return pygame.mixer.Sound(buffer=buf)

def create_powerup_sound():
    sample_rate = 22050
    duration = 0.18
    n_samples = int(sample_rate * duration)
    buf = array.array('h')
    for i in range(n_samples):
        freq = 300 + (i / n_samples) * 900
        t = i / sample_rate
        val = int(22000 * math.sin(2 * math.pi * freq * t))
        buf.append(val)
    return pygame.mixer.Sound(buffer=buf)

def create_bomb_sound():
    sample_rate = 22050
    duration = 0.4
    n_samples = int(sample_rate * duration)
    buf = array.array('h')
    for i in range(n_samples):
        decay = (1.0 - (i / n_samples)) ** 1.5
        noise = random.randint(-28000, 28000)
        buf.append(int(noise * decay))
    return pygame.mixer.Sound(buffer=buf)

sound_laser = create_laser_sound()
sound_explosion = create_explosion_sound()
sound_powerup = create_powerup_sound()
sound_bomb = create_bomb_sound()
sound_laser.set_volume(0.3)
sound_explosion.set_volume(0.6)
sound_powerup.set_volume(0.5)
sound_bomb.set_volume(0.7)

# --- BINTANG BACKGROUND ---
stars = []
for _ in range(90):
    stars.append({
        'x': random.randint(0, WIDTH),
        'y': random.randint(0, HEIGHT),
        'speed': random.uniform(0.5, 3.5),
        'size': random.randint(1, 3),
        'color': random.choice([(140, 180, 255), (255, 255, 255), (200, 220, 255)])
    })

# --- SISTEM PARTIKEL ---
particles = []

def create_explosion(x, y, color, count=25):
    for _ in range(count):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1, 6)
        particles.append([
            x, y,
            math.cos(angle) * speed,
            math.sin(angle) * speed,
            color,
            random.randint(3, 6),
            random.uniform(0.1, 0.25)
        ])

# --- CLASS MODEL POWER-UP (ENHANCED VISUAL & PHYSICS) ---
class PowerUpItem:
    def __init__(self, p_type, x, y):
        self.type = p_type  # 'rapid', 'shield', 'triple', 'bomb'
        self.base_x = x
        self.x = x
        self.y = y
        self.size = 18
        self.speed = 2.0
        self.angle = random.uniform(0, math.pi * 2)
        self.pulse = 0
        
        if self.type == "rapid":
            self.color = NEON_YELLOW
            self.label = "SPD"
        elif self.type == "shield":
            self.color = BLUE_SHIELD
            self.label = "SHD"
        elif self.type == "triple":
            self.color = MAGENTA_TRIPLE
            self.label = "TRI"
        elif self.type == "bomb":
            self.color = NEON_RED
            self.label = "BMB"

    def update(self):
        self.y += self.speed
        self.angle += 0.05
        # Movement Sway (Ayunan melayang Sinusoidal)
        self.x = self.base_x + math.sin(self.angle) * 20
        self.pulse = (math.sin(self.angle * 2) + 1) * 3

        # Trail Effect
        if random.random() < 0.3:
            particles.append([
                self.x, self.y,
                random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5),
                self.color, random.randint(2, 4), 0.15
            ])

    def draw(self, surface, font):
        cx, cy = int(self.x), int(self.y)
        r = int(self.size + self.pulse)

        # Outer Glow Circle
        pygame.draw.circle(surface, self.color, (cx, cy), r + 4, 1)
        pygame.draw.circle(surface, (15, 25, 45), (cx, cy), r)
        pygame.draw.circle(surface, self.color, (cx, cy), r, 2)

        # Label Text Inside
        t_surf = font.render(self.label, True, WHITE)
        surface.blit(t_surf, (cx - t_surf.get_width() // 2, cy - t_surf.get_height() // 2))

# --- STATE GAME ---
STATE_STAGE_MENU = "STAGE_MENU"
STATE_LEVEL_MENU = "LEVEL_MENU"
STATE_PLAYING = "PLAYING"
STATE_LEVEL_CLEAR = "LEVEL_CLEAR"
STATE_GAME_OVER = "GAME_OVER"
STATE_STAGE_CLEAR = "STAGE_CLEAR"
current_state = STATE_STAGE_MENU

# Player Setup
player_w, player_h = 44, 48
player_x = WIDTH // 2 - player_w // 2
player_y = HEIGHT - 80
player_speed = 8

# Bullets & Cooldown
bullets = []
bullet_speed = 14
shoot_cooldown = 0
BASE_SHOOT_DELAY = 14

# Active Power-Up Timers & Buffs
has_shield = False
rapid_fire_timer = 0
triple_shot_timer = 0
powerups = []
powerup_spawn_counter = 0

# Enemies & Level Data
enemies = []
spawn_delay = 35
spawn_counter = 0

current_stage = 1
selected_start_level = 1
current_level = 1
unlocked_level = 1
score = 0
TARGET_SCORE_LEVEL = 500

# Boss Setup
boss = None
boss_bullets = []
boss_bullet_speed = 6
boss_spawned = False

clock = pygame.time.Clock()
font_sub = pygame.font.SysFont("Consolas", 13, bold=True)
font_main = pygame.font.SysFont("Consolas", 18, bold=True)
font_title = pygame.font.SysFont("Consolas", 28, bold=True)
font_huge = pygame.font.SysFont("Consolas", 40, bold=True)

LEVEL_DATA_STAGE1 = [
    {"lvl": 1, "name": "LEVEL 1: WARM UP", "desc": "Target: 500 Pts (Musuh Lambat)", "color": CYAN_GLOW},
    {"lvl": 2, "name": "LEVEL 2: FAST ASSAULT", "desc": "Target: 500 Pts (Musuh Cepat)", "color": NEON_GREEN},
    {"lvl": 3, "name": "LEVEL 3: METEOR SWARM", "desc": "Target: 500 Pts (Padat Musuh)", "color": NEON_YELLOW},
    {"lvl": 4, "name": "LEVEL 4: ELITE VANGUARD", "desc": "Target: 500 Pts (Hyper Agresif)", "color": NEON_ORANGE},
    {"lvl": 5, "name": "LEVEL 5: BOSS MK-1", "desc": "BOS UTAMA - Defeat Boss!", "color": PURPLE_BOSS}
]

def start_game_at_level(lvl_num):
    global score, player_x, player_y, enemies, bullets, boss_bullets, particles, boss, shoot_cooldown, current_level, boss_spawned, spawn_delay, selected_start_level
    global has_shield, rapid_fire_timer, triple_shot_timer, powerups, powerup_spawn_counter
    
    selected_start_level = lvl_num
    current_level = lvl_num
    score = 0
    
    player_x = WIDTH // 2 - player_w // 2
    player_y = HEIGHT - 80
    enemies.clear()
    bullets.clear()
    boss_bullets.clear()
    particles.clear()
    powerups.clear()
    
    has_shield = False
    rapid_fire_timer = 0
    triple_shot_timer = 0
    powerup_spawn_counter = 0
    
    boss = None
    boss_spawned = False
    shoot_cooldown = 0
    spawn_delay = max(12, 38 - (current_level * 5))

def trigger_screen_bomb():
    global score
    sound_bomb.play()
    for e in enemies:
        create_explosion(e['x'] + 18, e['y'] + 18, NEON_RED, count=20)
        score += 25
    enemies.clear()

running = True

# Main Loop
while running:
    clock.tick(60)
    mouse_pos = pygame.mouse.get_pos()
    mouse_click = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_click = True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and current_state in [STATE_GAME_OVER, STATE_STAGE_CLEAR, STATE_LEVEL_CLEAR]:
                start_game_at_level(selected_start_level)
                current_state = STATE_PLAYING
            elif event.key == pygame.K_m and current_state in [STATE_GAME_OVER, STATE_STAGE_CLEAR, STATE_LEVEL_CLEAR]:
                current_state = STATE_LEVEL_MENU
            elif event.key == pygame.K_n and current_state == STATE_LEVEL_CLEAR:
                if current_level < 5:
                    start_game_at_level(current_level + 1)
                    current_state = STATE_PLAYING

    # Background Stars & Particle Updates
    for star in stars:
        star['y'] += star['speed']
        if star['y'] > HEIGHT:
            star['y'] = 0
            star['x'] = random.randint(0, WIDTH)

    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[5] -= p[6]
        if p[5] <= 0:
            particles.remove(p)

    # --- GAMEPLAY LOGIC ---
    if current_state == STATE_PLAYING:
        keys = pygame.key.get_pressed()

        # Check Level Completion
        if current_level < 5 and score >= TARGET_SCORE_LEVEL:
            if current_level + 1 > unlocked_level:
                unlocked_level = current_level + 1
            current_state = STATE_LEVEL_CLEAR

        # Movement
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and player_x > 0:
            player_x -= player_speed
        if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and player_x < WIDTH - player_w:
            player_x += player_speed

        # Power-Up Durations
        if rapid_fire_timer > 0:
            rapid_fire_timer -= 1
            current_shoot_delay = 5
        else:
            current_shoot_delay = BASE_SHOOT_DELAY

        if triple_shot_timer > 0:
            triple_shot_timer -= 1

        if shoot_cooldown > 0:
            shoot_cooldown -= 1

        # Shooting Mechanism (Single, Dual, or Triple)
        if keys[pygame.K_SPACE] and shoot_cooldown == 0:
            if triple_shot_timer > 0:
                # Triple Spread Shot
                bullets.append({'pos': [player_x + player_w // 2 - 2, player_y], 'vx': 0, 'vy': -bullet_speed})
                bullets.append({'pos': [player_x - 4, player_y + 10], 'vx': -3.5, 'vy': -bullet_speed + 1})
                bullets.append({'pos': [player_x + player_w + 4, player_y + 10], 'vx': 3.5, 'vy': -bullet_speed + 1})
            else:
                # Dual Standard Shot
                bullets.append({'pos': [player_x + 6, player_y + 10], 'vx': 0, 'vy': -bullet_speed})
                bullets.append({'pos': [player_x + player_w - 10, player_y + 10], 'vx': 0, 'vy': -bullet_speed})
            
            sound_laser.play()
            shoot_cooldown = current_shoot_delay

        # Engine Flame Particles
        engine_col = NEON_YELLOW if rapid_fire_timer > 0 else CYAN_GLOW
        particles.append([
            player_x + player_w // 2 + random.randint(-4, 4),
            player_y + player_h - 4,
            random.uniform(-0.5, 0.5), random.uniform(2, 4),
            engine_col, random.randint(2, 4), 0.2
        ])

        # --- SPAWN POWER-UP ITEMS ---
        powerup_spawn_counter += 1
        if powerup_spawn_counter >= 320:  # Spawn tiap ~5.3 detik
            chosen_type = random.choice(["rapid", "shield", "triple", "bomb"])
            powerups.append(PowerUpItem(chosen_type, random.randint(50, WIDTH - 70), -30))
            powerup_spawn_counter = 0

        # Update Power-Ups & Collision
        player_rect = pygame.Rect(player_x, player_y, player_w, player_h)
        for p in powerups[:]:
            p.update()
            p_rect = pygame.Rect(p.x - p.size, p.y - p.size, p.size * 2, p.size * 2)

            if player_rect.colliderect(p_rect):
                sound_powerup.play()
                if p.type == "rapid":
                    rapid_fire_timer = 420  # 7 detik
                    create_explosion(p.x, p.y, NEON_YELLOW, count=15)
                elif p.type == "shield":
                    has_shield = True
                    create_explosion(p.x, p.y, BLUE_SHIELD, count=15)
                elif p.type == "triple":
                    triple_shot_timer = 480  # 8 detik
                    create_explosion(p.x, p.y, MAGENTA_TRIPLE, count=15)
                elif p.type == "bomb":
                    trigger_screen_bomb()

                powerups.remove(p)
            elif p.y > HEIGHT + 40:
                powerups.remove(p)

        # SPAWN ENEMIES / BOSS
        if current_level == 5:
            if boss is None and not boss_spawned:
                boss = {
                    'x': WIDTH // 2 - 65, 'y': 70, 'w': 130, 'h': 75,
                    'hp': 75, 'max_hp': 75, 'dir': 1, 'speed': 3.5, 'shoot_counter': 0
                }
                boss_spawned = True
                enemies.clear()
        else:
            spawn_counter += 1
            if spawn_counter >= spawn_delay:
                enemies.append({
                    'x': random.randint(10, WIDTH - 50),
                    'y': -40, 'w': 36, 'h': 36,
                    'speed': random.uniform(3, 3 + current_level * 0.7)
                })
                spawn_counter = 0

        # Update Boss
        if boss:
            boss['x'] += boss['speed'] * boss['dir']
            if boss['x'] <= 20 or boss['x'] + boss['w'] >= WIDTH - 20:
                boss['dir'] *= -1

            boss['shoot_counter'] += 1
            if boss['shoot_counter'] >= 28:
                boss_bullets.append([boss['x'] + 20, boss['y'] + boss['h']])
                boss_bullets.append([boss['x'] + boss['w'] - 20, boss['y'] + boss['h']])
                sound_laser.play()
                boss['shoot_counter'] = 0

        # Update Boss Bullets
        for b_bullet in boss_bullets[:]:
            b_bullet[1] += boss_bullet_speed
            if b_bullet[1] > HEIGHT:
                boss_bullets.remove(b_bullet)
            else:
                b_rect = pygame.Rect(b_bullet[0], b_bullet[1], 6, 16)
                if player_rect.colliderect(b_rect):
                    boss_bullets.remove(b_bullet)
                    if has_shield:
                        has_shield = False
                        create_explosion(player_x + 22, player_y + 24, BLUE_SHIELD, count=35)
                        sound_explosion.play()
                    else:
                        create_explosion(player_x + 22, player_y + 24, CYAN_GLOW, count=40)
                        sound_explosion.play()
                        current_state = STATE_GAME_OVER

        # Update Player Bullets
        for bullet in bullets[:]:
            bullet['pos'][0] += bullet['vx']
            bullet['pos'][1] += bullet['vy']

            if bullet['pos'][1] < 0 or bullet['pos'][0] < 0 or bullet['pos'][0] > WIDTH:
                bullets.remove(bullet)
            elif boss:
                b_rect = pygame.Rect(bullet['pos'][0], bullet['pos'][1], 5, 14)
                boss_rect = pygame.Rect(boss['x'], boss['y'], boss['w'], boss['h'])
                if boss_rect.colliderect(b_rect):
                    if bullet in bullets:
                        bullets.remove(bullet)
                    boss['hp'] -= 1
                    create_explosion(bullet['pos'][0], bullet['pos'][1], NEON_YELLOW, count=6)
                    
                    if boss['hp'] <= 0:
                        create_explosion(boss['x'] + boss['w']//2, boss['y'] + boss['h']//2, PURPLE_BOSS, count=80)
                        sound_explosion.play()
                        score += 500
                        boss = None
                        boss_bullets.clear()
                        current_state = STATE_STAGE_CLEAR

        # Update Enemies & Collisions
        for enemy in enemies[:]:
            enemy['y'] += enemy['speed']
            enemy_rect = pygame.Rect(enemy['x'], enemy['y'], enemy['w'], enemy['h'])

            # Hit Player
            if player_rect.colliderect(enemy_rect):
                enemies.remove(enemy)
                if has_shield:
                    has_shield = False
                    create_explosion(player_x + 22, player_y + 24, BLUE_SHIELD, count=35)
                    sound_explosion.play()
                else:
                    create_explosion(player_x + 22, player_y + 24, CYAN_GLOW, count=40)
                    sound_explosion.play()
                    current_state = STATE_GAME_OVER
                    break

            # Hit Bullets
            enemy_destroyed = False
            for bullet in bullets[:]:
                bullet_rect = pygame.Rect(bullet['pos'][0], bullet['pos'][1], 5, 14)
                if enemy_rect.colliderect(bullet_rect):
                    bullets.remove(bullet)
                    create_explosion(enemy['x'] + 18, enemy['y'] + 18, NEON_ORANGE)
                    sound_explosion.play()
                    if enemy in enemies:
                        enemies.remove(enemy)
                    score += 25
                    enemy_destroyed = True
                    break

            if not enemy_destroyed and enemy['y'] > HEIGHT:
                if enemy in enemies:
                    enemies.remove(enemy)

    # --- RENDERING ---
    screen.fill(BG_DARK)

    # Render Stars & Particles
    for star in stars:
        pygame.draw.circle(screen, star['color'], (int(star['x']), int(star['y'])), star['size'])
    for p in particles:
        pygame.draw.circle(screen, p[4], (int(p[0]), int(p[1])), max(1, int(p[5])))

    # MENU STAGE
    if current_state == STATE_STAGE_MENU:
        t_title = font_huge.render("SELECT STAGE", True, CYAN_GLOW)
        screen.blit(t_title, (WIDTH // 2 - t_title.get_width() // 2, 70))

        s1_rect = pygame.Rect(WIDTH // 2 - 220, 180, 440, 85)
        is_hover1 = s1_rect.collidepoint(mouse_pos)
        color_s1 = CYAN_GLOW if is_hover1 else CYAN_DARK

        pygame.draw.rect(screen, (15, 25, 45), s1_rect, border_radius=10)
        pygame.draw.rect(screen, color_s1, s1_rect, 3, border_radius=10)
        
        screen.blit(font_title.render("STAGE 1: NEON NEBULA", True, WHITE), (s1_rect.x + 20, s1_rect.y + 14))
        screen.blit(font_main.render(f"Levels Unlocked: {unlocked_level}/5", True, NEON_YELLOW), (s1_rect.x + 20, s1_rect.y + 50))

        if is_hover1 and mouse_click:
            current_state = STATE_LEVEL_MENU

        for idx, (s_name, pos_y) in enumerate([("STAGE 2: ASTEROID BELT", 295), ("STAGE 3: VOID MATRIX", 410)]):
            s_rect = pygame.Rect(WIDTH // 2 - 220, pos_y, 440, 85)
            pygame.draw.rect(screen, (15, 18, 28), s_rect, border_radius=10)
            pygame.draw.rect(screen, GRAY_LOCKED, s_rect, 2, border_radius=10)
            screen.blit(font_title.render(s_name, True, TEXT_LOCKED), (s_rect.x + 20, s_rect.y + 18))
            screen.blit(font_main.render("[LOCKED]", True, NEON_RED), (s_rect.x + 20, s_rect.y + 50))

    # MENU LEVEL
    elif current_state == STATE_LEVEL_MENU:
        t_title = font_title.render("STAGE 1: SELECT LEVEL", True, CYAN_GLOW)
        screen.blit(t_title, (WIDTH // 2 - t_title.get_width() // 2, 40))

        start_y = 100
        for i, lvl in enumerate(LEVEL_DATA_STAGE1):
            is_unlocked = lvl["lvl"] <= unlocked_level
            btn_rect = pygame.Rect(WIDTH // 2 - 240, start_y + (i * 78), 480, 68)

            if is_unlocked:
                is_hover = btn_rect.collidepoint(mouse_pos)
                border_col = lvl["color"] if is_hover else CYAN_DARK
                bg_col = (12, 20, 38)
                text_title_col = lvl["color"]
                text_desc_col = WHITE
                desc_text = lvl['desc']
            else:
                is_hover = False
                border_col = GRAY_LOCKED
                bg_col = (15, 18, 28)
                text_title_col = TEXT_LOCKED
                text_desc_col = NEON_RED
                desc_text = "[LOCKED] Selesaikan level sebelumnya"

            pygame.draw.rect(screen, bg_col, btn_rect, border_radius=8)
            pygame.draw.rect(screen, border_col, btn_rect, 2 if not is_hover else 3, border_radius=8)

            screen.blit(font_main.render(lvl["name"], True, text_title_col), (btn_rect.x + 20, btn_rect.y + 12))
            screen.blit(font_sub.render(desc_text, True, text_desc_col), (btn_rect.x + 20, btn_rect.y + 38))

            if is_unlocked and is_hover and mouse_click:
                start_game_at_level(lvl["lvl"])
                current_state = STATE_PLAYING

        back_rect = pygame.Rect(20, 20, 100, 35)
        is_back_hover = back_rect.collidepoint(mouse_pos)
        pygame.draw.rect(screen, CYAN_DARK if is_back_hover else (20, 30, 50), back_rect, border_radius=6)
        pygame.draw.rect(screen, CYAN_GLOW, back_rect, 1, border_radius=6)
        screen.blit(font_sub.render("< BACK", True, WHITE), (back_rect.x + 22, back_rect.y + 10))

        if is_back_hover and mouse_click:
            current_state = STATE_STAGE_MENU

    # GAMEPLAY PLAYING
    elif current_state == STATE_PLAYING:
        # Render Power-Up Items
        for p in powerups:
            p.draw(screen, font_sub)

        # Render Bullets
        for b in bullets:
            pygame.draw.circle(screen, CYAN_GLOW if triple_shot_timer == 0 else MAGENTA_TRIPLE, 
                               (int(b['pos'][0]), int(b['pos'][1])), 3)
        for b_bullet in boss_bullets:
            pygame.draw.rect(screen, NEON_RED, (b_bullet[0], b_bullet[1], 6, 16), border_radius=3)

        # Render Player Ship Model (Dynamic Adaptation)
        cx = player_x + player_w // 2
        pts_ship = [
            (cx, player_y),
            (player_x, player_y + player_h),
            (player_x + 12, player_y + player_h - 10),
            (cx, player_y + player_h - 4),
            (player_x + player_w - 12, player_y + player_h - 10),
            (player_x + player_w, player_y + player_h)
        ]
        pygame.draw.polygon(screen, CYAN_DARK, pts_ship)
        pygame.draw.polygon(screen, CYAN_GLOW, pts_ship, 2)

        # Visual Pod Tembakan Tambahan jika Triple Shot Aktif
        if triple_shot_timer > 0:
            pygame.draw.rect(screen, MAGENTA_TRIPLE, (player_x - 6, player_y + 18, 5, 14), border_radius=2)
            pygame.draw.rect(screen, MAGENTA_TRIPLE, (player_x + player_w + 1, player_y + 18, 5, 14), border_radius=2)

        # Visual Aura Perisai (Pulsing Shield)
        if has_shield:
            shield_pulse = math.sin(pygame.time.get_ticks() * 0.01) * 3
            pygame.draw.circle(screen, BLUE_SHIELD, (cx, player_y + player_h // 2), int(34 + shield_pulse), 2)

        # Render Musuh Biasa
        for enemy in enemies:
            ex, ey = enemy['x'], enemy['y']
            ew, eh = enemy['w'], enemy['h']
            ecx, ecy = ex + ew // 2, ey + eh // 2
            pts_enemy = [(ecx, ey), (ex + ew, ecy), (ecx, ey + eh), (ex, ecy)]
            pygame.draw.polygon(screen, NEON_RED, pts_enemy)
            pygame.draw.polygon(screen, WHITE, pts_enemy, 1)

        # Render Boss
        if boss:
            bx, by = boss['x'], boss['y']
            bw, bh = boss['w'], boss['h']
            bcx = bx + bw // 2
            pts_boss = [(bcx, by + bh), (bx, by + 15), (bx + 25, by), (bx + bw - 25, by), (bx + bw, by + 15)]
            pygame.draw.polygon(screen, PURPLE_BOSS, pts_boss)
            pygame.draw.polygon(screen, WHITE, pts_boss, 2)
            pygame.draw.circle(screen, NEON_RED, (bcx, by + 30), 14)

            bar_w, bar_h = 400, 14
            bar_x = WIDTH // 2 - bar_w // 2
            hp_pct = max(0, boss['hp']) / boss['max_hp']
            pygame.draw.rect(screen, (30, 10, 30), (bar_x, 55, bar_w, bar_h), border_radius=4)
            pygame.draw.rect(screen, NEON_RED, (bar_x, 55, int(bar_w * hp_pct), bar_h), border_radius=4)
            pygame.draw.rect(screen, WHITE, (bar_x, 55, bar_w, bar_h), 1, border_radius=4)

        # HUD Top Bar Panel
        ui_panel = pygame.Surface((WIDTH, 48), pygame.SRCALPHA)
        ui_panel.fill((12, 18, 36, 210))
        screen.blit(ui_panel, (0, 0))
        pygame.draw.line(screen, CYAN_DARK, (0, 48), (WIDTH, 48), 2)

        screen.blit(font_main.render(f"STAGE: {current_stage}", True, CYAN_GLOW), (20, 13))
        screen.blit(font_main.render(f"LEVEL: {current_level}/5", True, NEON_GREEN), (140, 13))
        
        if current_level < 5:
            screen.blit(font_main.render(f"SCORE: {score}/{TARGET_SCORE_LEVEL}", True, NEON_YELLOW), (260, 13))
        else:
            screen.blit(font_main.render("TARGET: DEFEAT BOSS!", True, NEON_RED), (260, 13))

        # HUD Active Power-Up Progress Bars
        hud_x = 520
        if has_shield:
            pygame.draw.circle(screen, BLUE_SHIELD, (hud_x + 8, 24), 7)
            screen.blit(font_sub.render("SHD", True, BLUE_SHIELD), (hud_x + 20, 16))
            hud_x += 65

        if rapid_fire_timer > 0:
            bar_pct = rapid_fire_timer / 420
            pygame.draw.rect(screen, (40, 40, 10), (hud_x, 26, 50, 6), border_radius=2)
            pygame.draw.rect(screen, NEON_YELLOW, (hud_x, 26, int(50 * bar_pct), 6), border_radius=2)
            screen.blit(font_sub.render("SPD", True, NEON_YELLOW), (hud_x, 12))
            hud_x += 65

        if triple_shot_timer > 0:
            bar_pct = triple_shot_timer / 480
            pygame.draw.rect(screen, (40, 10, 30), (hud_x, 26, 50, 6), border_radius=2)
            pygame.draw.rect(screen, MAGENTA_TRIPLE, (hud_x, 26, int(50 * bar_pct), 6), border_radius=2)
            screen.blit(font_sub.render("TRI", True, MAGENTA_TRIPLE), (hud_x, 12))

    # OVERLAYS
    elif current_state == STATE_LEVEL_CLEAR:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 18, 25, 220))
        screen.blit(overlay, (0, 0))

        t_win = font_huge.render(f"LEVEL {current_level} CLEARED!", True, NEON_GREEN)
        t_sub = font_main.render("TARGET SCORE 500 REACHED!", True, WHITE)
        t_next = font_main.render("PRESS 'N' FOR NEXT LEVEL | PRESS 'M' FOR MENU", True, CYAN_GLOW)

        screen.blit(t_win, (WIDTH // 2 - t_win.get_width() // 2, HEIGHT // 2 - 50))
        screen.blit(t_sub, (WIDTH // 2 - t_sub.get_width() // 2, HEIGHT // 2 + 10))
        screen.blit(t_next, (WIDTH // 2 - t_next.get_width() // 2, HEIGHT // 2 + 60))

    elif current_state == STATE_GAME_OVER:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((18, 5, 10, 220))
        screen.blit(overlay, (0, 0))

        t_go = font_title.render("GAME OVER - MISSION FAILED", True, NEON_RED)
        t_score = font_main.render(f"SCORE REACHED: {score}", True, WHITE)
        t_restart = font_main.render("PRESS 'R' TO RESTART | PRESS 'M' FOR LEVEL MENU", True, CYAN_GLOW)

        screen.blit(t_go, (WIDTH // 2 - t_go.get_width() // 2, HEIGHT // 2 - 50))
        screen.blit(t_score, (WIDTH // 2 - t_score.get_width() // 2, HEIGHT // 2 + 10))
        screen.blit(t_restart, (WIDTH // 2 - t_restart.get_width() // 2, HEIGHT // 2 + 60))

    elif current_state == STATE_STAGE_CLEAR:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 25, 15, 220))
        screen.blit(overlay, (0, 0))

        t_win = font_huge.render("STAGE 1 CLEARED!", True, NEON_GREEN)
        t_sub = font_main.render("CONGRATULATIONS! FINAL BOSS DEFEATED!", True, WHITE)
        t_restart = font_main.render("PRESS 'R' TO REPLAY BOSS | PRESS 'M' FOR LEVEL MENU", True, CYAN_GLOW)

        screen.blit(t_win, (WIDTH // 2 - t_win.get_width() // 2, HEIGHT // 2 - 50))
        screen.blit(t_sub, (WIDTH // 2 - t_sub.get_width() // 2, HEIGHT // 2 + 10))
        screen.blit(t_restart, (WIDTH // 2 - t_restart.get_width() // 2, HEIGHT // 2 + 60))

    pygame.display.flip()

pygame.quit()