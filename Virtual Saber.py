import cv2
import mediapipe as mp
import pygame
import random
import math
from abc import ABC, abstractmethod

# --- KONFIGURASI GLOBAL ---
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 215, 0)
GRAY = (100, 100, 100)

# ==========================================
# BAGIAN 1: OOP CORE (Sesuai Tugas)
# ==========================================

class GameObject(ABC):
    """
    Inheritance
    """
    def __init__(self, speed_range, gravity):
        # [OOP Requirement]: Encapsulation (Private Attributes)
        self.__x = random.randint(100, SCREEN_WIDTH - 100)
        self.__y = SCREEN_HEIGHT + 50
        self.__speed_range = speed_range
        self.__gravity_val = gravity
        self.__speed_x = random.randint(-6, 6)
        
        # Set speed_y awal berdasarkan range level
        min_s, max_s = self.__speed_range
        self.__speed_y = random.randint(min_s, max_s)
        
        self.__active = True
        self.__size = 45

    # --- Encapsulation: Getter & Setter ---
    def get_pos(self):
        return (self.__x, self.__y)

    def is_active(self):
        return self.__active

    def set_active(self, status):
        self.__active = status
    
    def get_size(self):
        return self.__size

    def move(self):
        """Logika pergerakan objek"""
        if self.__active:
            self.__x += self.__speed_x
            self.__y += self.__speed_y
            self.__speed_y += self.__gravity_val

            if self.__y > SCREEN_HEIGHT + 100:
                self.reset_position()

    def reset_position(self):
        self.__x = random.randint(100, SCREEN_WIDTH - 100)
        self.__y = SCREEN_HEIGHT + 50
        min_s, max_s = self.__speed_range
        self.__speed_y = random.randint(min_s, max_s)
        self.__speed_x = random.randint(-6, 6)
        self.__active = True

    # [OOP Requirement]: Polymorphism (Abstract Methods)
    @abstractmethod
    def draw(self, surface):
        pass

    @abstractmethod
    def on_slice(self):
        pass

class Fruit(GameObject):
    """[OOP Requirement]: Inheritance (Child Class 1)"""
    def __init__(self, speed_range, gravity, image):
        super().__init__(speed_range, gravity)
        self.image = image

    def draw(self, surface):
        if self.is_active():
            x, y = self.get_pos()
            rect = self.image.get_rect(center=(int(x), int(y)))
            surface.blit(self.image, rect)

    def on_slice(self):
        self.set_active(False)
        self.reset_position()
        return 1 # Poin Positif

class Bomb(GameObject):
    """[OOP Requirement]: Inheritance (Child Class 2)"""
    def __init__(self, speed_range, gravity, image):
        super().__init__(speed_range, gravity)
        self.image = image

    def draw(self, surface):
        if self.is_active():
            x, y = self.get_pos()
            rect = self.image.get_rect(center=(int(x), int(y)))
            surface.blit(self.image, rect)

    def on_slice(self):
        self.set_active(False)
        self.reset_position()
        return -10 # Poin Negatif

# ==========================================
# BAGIAN 2: UI COMPONENTS (Encapsulated)
# ==========================================

class Button:
    """Class Button yang juga menerapkan Encapsulation"""
    def __init__(self, text, x, y, w, h, color, hover_color):
        self.__rect = pygame.Rect(x, y, w, h)
        self.__text = text
        self.__color = color
        self.__hover_color = hover_color
        self.__font = pygame.font.Font(None, 40)

    def draw(self, surface):
        mouse_pos = pygame.mouse.get_pos()
        # Logika visual hover
        current_color = self.__hover_color if self.__rect.collidepoint(mouse_pos) else self.__color
        
        pygame.draw.rect(surface, current_color, self.__rect, border_radius=12)
        pygame.draw.rect(surface, WHITE, self.__rect, 2, border_radius=12)
        
        text_surf = self.__font.render(self.__text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.__rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: # Klik kiri
                return self.__rect.collidepoint(event.pos)
        return False

# ==========================================
# BAGIAN 3: LEVEL MANAGEMENT
# ==========================================

class LevelManager:
    """Class khusus untuk menangani data level (Single Responsibility)"""
    def __init__(self):
        # Konfigurasi Level (Semakin tinggi level, semakin sulit)
        self.__levels = {
            1: {"target": 15,  "fail": -10, "speed": (-24, -18), "bombs": 1, "fruits": 2, "gravity": 0.6},
            2: {"target": 35,  "fail": -10, "speed": (-28, -22), "bombs": 1, "fruits": 3, "gravity": 0.7},
            3: {"target": 60,  "fail": -10, "speed": (-32, -26), "bombs": 2, "fruits": 3, "gravity": 0.8},
            4: {"target": 90,  "fail": -10, "speed": (-35, -28), "bombs": 3, "fruits": 3, "gravity": 0.9},
            5: {"target": 999, "fail": -10, "speed": (-38, -30), "bombs": 4, "fruits": 4, "gravity": 1.0}
        }
    
    def get_level_data(self, level):
        return self.__levels.get(level, self.__levels[1])

# ==========================================
# BAGIAN 4: GAME ENGINE (Main Class)
# ==========================================

class GameEngine:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Virtual Saber OOP Project")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 45)
        self.title_font = pygame.font.Font(None, 80)
        # --- LOAD ASSETS ---
        self.bg_image = pygame.image.load(
            "assets/background/background.jpeg"
        ).convert()
        self.bg_image = pygame.transform.scale(
            self.bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        self.fruit_images = []
        self.bomb_image = pygame.image.load(
            "Assets/bom/bom.png"
        ).convert_alpha()
        self.bomb_image = pygame.transform.scale(self.bomb_image, (90, 90))

        for i in range(1, 13):
            img = pygame.image.load(f"Assets/buah/buah{i:02}.png").convert_alpha()
            img = pygame.transform.scale(img, (90, 90))
            self.fruit_images.append(img)
                # --- LOAD SOUND ---
        pygame.mixer.music.load("assets/sound/background.wav")
        pygame.mixer.music.set_volume(0.25)   # background KECIL
        pygame.mixer.music.play(-1)            # loop halus

        self.sfx_slice = pygame.mixer.Sound("assets/sound/splash.wav")
        self.sfx_slice.set_volume(1.0)         # splash BESAR


        
        # Tools
        self.level_manager = LevelManager()
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
        self.cap = cv2.VideoCapture(0)

        # Game State Variables
        self.state = "MENU" # MENU, PLAYING, INSTRUCTIONS, LEVEL_UP, GAME_OVER
        self.current_level = 1
        self.score = 0
        
        # [OOP Requirement]: Data Structure (List)
        self.game_objects = [] 

        # UI Buttons Initialization
        self.__init_buttons()

    def __init_buttons(self):
        """Inisialisasi semua tombol"""
        center_x = (SCREEN_WIDTH - 220) // 2
        self.btn_start = Button("MULAI MAIN", center_x, 250, 220, 60, GREEN, (0, 200, 0))
        self.btn_help  = Button("CARA MAIN", center_x, 330, 220, 60, BLUE, (0, 0, 200))
        self.btn_quit  = Button("KELUAR", center_x, 410, 220, 60, RED, (200, 0, 0))
        
        self.btn_next  = Button("LEVEL SELANJUTNYA", center_x - 40, 300, 300, 60, GREEN, (0, 200, 0))
        self.btn_retry = Button("COBA LAGI", center_x, 350, 220, 60, GREEN, (0, 200, 0))
        self.btn_menu  = Button("KE MENU", center_x, 420, 220, 60, GRAY, (150, 150, 150))
        self.btn_back  = Button("KEMBALI", center_x, 450, 220, 60, GRAY, (150, 150, 150))

    def _start_level(self, level):
        """Setup objek game berdasarkan level"""
        self.current_level = level
        data = self.level_manager.get_level_data(level)
        self.game_objects.clear()
        
        # Polymorphism: Menambahkan Fruit dan Bomb ke list yang sama
        for _ in range(data["fruits"]):
            img = random.choice(self.fruit_images)
            self.game_objects.append(Fruit(data["speed"], data["gravity"], img))
        for _ in range(data["bombs"]):
            self.game_objects.append(
                Bomb(data["speed"], data["gravity"], self.bomb_image)
            )

    def _reset_game(self):
        self.score = 0
        self._start_level(1)
        self.state = "PLAYING"

    def _detect_hand_pos(self, img):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = self.hands.process(img_rgb)
        if results.multi_hand_landmarks:
            for hand_lms in results.multi_hand_landmarks:
                lm = hand_lms.landmark[8] # Telunjuk
                cx, cy = int(lm.x * SCREEN_WIDTH), int(lm.y * SCREEN_HEIGHT)
                return (cx, cy), True
        return (0, 0), False

    def _draw_text_centered(self, text, font, color, offset_y=0):
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + offset_y))
        self.screen.blit(surf, rect)

    def run(self):
        running = True
        while running:
            # 1. EVENT HANDLING
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    running = False
                
                # Handling Tombol
                if self.state == "MENU":
                    if self.btn_start.is_clicked(event): self._reset_game()
                    if self.btn_help.is_clicked(event): self.state = "INSTRUCTIONS"
                    if self.btn_quit.is_clicked(event): running = False
                
                elif self.state == "INSTRUCTIONS":
                    if self.btn_back.is_clicked(event): self.state = "MENU"
                
                elif self.state == "LEVEL_UP":
                    if self.btn_next.is_clicked(event):
                        self.score = 0 
                        self._start_level(self.current_level + 1)
                        self.state = "PLAYING"
                
                elif self.state == "GAME_OVER":
                    if self.btn_retry.is_clicked(event): self._reset_game()
                    if self.btn_menu.is_clicked(event): self.state = "MENU"

            # 2. VISION PROCESSING
            success, img = self.cap.read()
            if not success: break
            img = cv2.flip(img, 1)
            finger_pos, hand_detected = self._detect_hand_pos(img)

            # 3. RENDERING & LOGIC
            self.screen.blit(self.bg_image, (0, 0))

            if self.state == "MENU":
                self._draw_text_centered("VIRTUAL SABER", self.title_font, WHITE, -150)
                # self._draw_text_centered("Tugas Python OOP", self.font, YELLOW, -100)
                self.btn_start.draw(self.screen)
                self.btn_help.draw(self.screen)
                self.btn_quit.draw(self.screen)

            elif self.state == "INSTRUCTIONS":
                self._draw_text_centered("CARA BERMAIN", self.title_font, YELLOW, -180)
                lines = [
                    "1. Gunakan Jari Telunjuk sebagai pedang.",
                    "2. Potong Buah (Lingkaran) = +1 Poin.",
                    "3. Jangan potong Bom (Kotak) = -10 Poin.",
                    "4. Capai target skor untuk naik Level.",
                    "5. Semakin tinggi level, semakin cepat!"
                ]
                for i, line in enumerate(lines):
                    self._draw_text_centered(line, self.font, WHITE, -80 + (i*50))
                self.btn_back.draw(self.screen)

            elif self.state == "PLAYING":
                # Logic Level
                level_data = self.level_manager.get_level_data(self.current_level)
                
                # Cek Kondisi Menang/Kalah
                if self.score >= level_data["target"]:
                    if self.current_level < 5:
                        self.state = "LEVEL_UP"
                    else:
                         self._draw_text_centered("YOU WIN!", self.title_font, GREEN)
                
                if self.score <= level_data["fail"]:
                    self.state = "GAME_OVER"

                # Gambar Jari
                if hand_detected:
                    pygame.draw.circle(self.screen, WHITE, finger_pos, 15)
                    # Deteksi Tabrakan
                    for obj in self.game_objects:
                        if obj.is_active():
                            ox, oy = obj.get_pos()
                            # Hitung jarak
                            dist = math.sqrt((ox - finger_pos[0])**2 + (oy - finger_pos[1])**2)
                            if dist < obj.get_size() + 10:
                                result = obj.on_slice()
                                self.score += result

                                if result > 0:  # hanya buah
                                    self.sfx_slice.play()


                # Gambar & Gerakkan Objek
                for obj in self.game_objects:
                    obj.move()
                    obj.draw(self.screen)

                # UI Game
                score_surf = self.font.render(f"Skor: {self.score} / {level_data['target']}", True, WHITE)
                level_surf = self.font.render(f"Level: {self.current_level}", True, YELLOW)
                self.screen.blit(score_surf, (20, 20))
                self.screen.blit(level_surf, (20, 60))

            elif self.state == "LEVEL_UP":
                self.screen.fill((0, 50, 0)) # Background Hijau
                self._draw_text_centered(f"LEVEL {self.current_level} SELESAI!", self.title_font, WHITE, -100)
                self.btn_next.draw(self.screen)

            elif self.state == "GAME_OVER":
                self.screen.fill((50, 0, 0)) # Background Merah
                self._draw_text_centered("GAME OVER", self.title_font, RED, -100)
                self._draw_text_centered(f"Skor Akhir: {self.score}", self.font, WHITE, -40)
                self.btn_retry.draw(self.screen)
                self.btn_menu.draw(self.screen)

            pygame.display.flip()
            self.clock.tick(60)

        self.cap.release()
        pygame.quit()

if __name__ == "__main__":
    game = GameEngine()
    game.run()