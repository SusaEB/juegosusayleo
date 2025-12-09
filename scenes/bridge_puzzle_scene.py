import pygame
from settings import WIDTH, HEIGHT, PALETTE
from engine.scene import Scene
from engine.ui import Button
from engine.audio import Audio
from engine.narrator import Narrator

class BridgePuzzleScene(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.manager = manager
        self.state = state
        self.audio = audio

        # Fondo
        try:
            bg_img = pygame.image.load("assets/images/elfondodelpuente.jpeg").convert()
            self.bg = pygame.transform.smoothscale(bg_img, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill(PALETTE["bg"])
            print("No se pudo cargar la imagen de fondo del puente")

        # Puzzle
        self.piece_images = []
        self.pieces = []
        self.selected_piece = None
        self.offset_x = 0
        self.offset_y = 0
        piece_files = ["assets/images/pieza1.jpeg",
                       "assets/images/pieza2.jpeg",
                       "assets/images/pieza3.jpeg"]
        piece_positions = [(200, 400), (300, 400), (500, 400)]
        correct_positions = [(200, 200), (400, 200), (600, 200)]
        for i in range(3):
            try:
                img = pygame.image.load(piece_files[i]).convert_alpha()
                img = pygame.transform.smoothscale(img, (150, 100))
                self.piece_images.append(img)
                rect = img.get_rect(topleft=piece_positions[i])
                self.pieces.append({"image": img, "rect": rect, "correct_pos": correct_positions[i]})
            except:
                print(f"No se pudo cargar la pieza {i+1}")

        self.completed = False

        # Botón para cruzar el puente
        self.font_btn = pygame.font.SysFont("arial", 26)
        btn_w, btn_h = 200, 50
        self.cross_button = Button(
            rect=pygame.Rect(WIDTH // 2 - btn_w // 2, HEIGHT - 80, btn_w, btn_h),
            text="Cruzar",
            font=self.font_btn,
            on_click=self.start_crossing
        )
        self.buttons = []

        # Luna
        try:
            luna_img = pygame.image.load("assets/images/luna.png").convert_alpha()
            self.hero_width = 100
            self.hero_height = 150
            self.luna = pygame.transform.smoothscale(luna_img, (self.hero_width, self.hero_height))
        except:
            self.luna = None
        self.luna_x = WIDTH + 50  # empezará fuera de la derecha
        self.luna_y = HEIGHT - self.hero_height - 150
        self.crossing = False
        self.cross_speed = 200
        self.falling = False
        self.fall_x = self.luna_x
        self.fall_y = self.luna_y
        self.angle = 0  # para rotación dramática

        # Pozo
        try:
            pozo_img = pygame.image.load("assets/images/pozo1.png").convert_alpha()
            self.pozo = pygame.transform.smoothscale(pozo_img, (200, 200))
        except:
            self.pozo = None
        self.pozo_x = 50
        self.pozo_y = HEIGHT - 150

        # Temporizador para botón
        self.timer = 0.0
        self.button_delay = 5.0  # segundos antes de que aparezca el botón

        # Narrador
        self.narrator = Narrator(pygame.font.SysFont("arial", 24))
        self.narrator.say("Debes armar el puente para poder cruzar.")

    def start_crossing(self):
        self.crossing = True
        self.buttons = []  # ocultar botón cuando empieza a cruzar

    def on_enter(self):
        print("Entrando a BridgePuzzleScene")
        self.audio.play_ambience()
    # Mensaje del Zorro antes de mostrar el puzzle
        self.narrator.say("Zorro: ¡Como no me ayudaste, tendrás que completar el puzzle del puente tú sola!")


    def handle_event(self, event):
        # Puzzle y botón
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for p in self.pieces:
                if p["rect"].collidepoint(event.pos):
                    self.selected_piece = p
                    self.offset_x = p["rect"].x - event.pos[0]
                    self.offset_y = p["rect"].y - event.pos[1]
                    break
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.selected_piece:
                correct = self.selected_piece["correct_pos"]
                if abs(self.selected_piece["rect"].x - correct[0]) < 20 and \
                   abs(self.selected_piece["rect"].y - correct[1]) < 20:
                    self.selected_piece["rect"].topleft = correct
                self.selected_piece = None
        elif event.type == pygame.MOUSEMOTION:
            if self.selected_piece:
                self.selected_piece["rect"].x = event.pos[0] + self.offset_x
                self.selected_piece["rect"].y = event.pos[1] + self.offset_y

        for b in self.buttons:
            b.handle_event(event)

    def update(self, dt):
        # Verificar puzzle
        self.completed = all(p["rect"].topleft == p["correct_pos"] for p in self.pieces)
        if self.completed:
            self.narrator.say("¡Puente armado! Puedes cruzar.")

        # Temporizador para mostrar botón después de 5 segundos
        if not self.crossing:
            self.timer += dt
            if self.timer >= self.button_delay and self.cross_button not in self.buttons:
                self.buttons.append(self.cross_button)

        # Animación de Luna cruzando
        if self.crossing and not self.falling:
            if self.luna_x > self.pozo_x + 50:
                self.luna_x -= self.cross_speed * dt
            else:
                # Inicia caída dramática
                self.falling = True
                self.fall_x = self.luna_x
                self.fall_y = self.luna_y
                self.fall_speed_y = 0
                self.fall_speed_x = 0

        # Caída dramática hacia el pozo
        if self.falling:
            # Aceleración fuerte vertical
            self.fall_speed_y += 1200 * dt  # gravedad más intensa
            self.fall_y += self.fall_speed_y * dt

            # Tirón horizontal hacia el pozo
            dx = (self.pozo_x + 50 - self.fall_x)
            self.fall_speed_x += dx * 5 * dt
            self.fall_x += self.fall_speed_x * dt

            # Rotación ligera para dramatismo
            self.angle = min(90, self.angle + 400 * dt)

            if self.fall_y > self.pozo_y + 50:
                from scenes.pozo_scene import PozoScene
                try:
                    self.manager.replace(PozoScene(self.manager, self.state, self.audio))
                    print("Luna cayó al pozo, cambiando a PozoScene...")
                except Exception as e:
                    print("Error al cambiar a PozoScene:", e)

        self.narrator.update(dt)

    def draw(self):
        surf = self.manager.screen
        surf.blit(self.bg, (0, 0))

        # Dibujar piezas del puzzle
        for p in self.pieces:
            surf.blit(p["image"], p["rect"])

        # Dibujar Luna (cruzando o cayendo)
        if self.crossing:
            if not self.falling:
                if self.luna:
                    surf.blit(self.luna, (self.luna_x, self.luna_y))
            else:
                if self.luna:
                    # Aplicar rotación durante la caída
                    rotated_luna = pygame.transform.rotate(self.luna, self.angle)
                    rect = rotated_luna.get_rect(center=(self.fall_x + self.hero_width//2, self.fall_y + self.hero_height//2))
                    surf.blit(rotated_luna, rect.topleft)

        # Dibujar pozo **después de Luna** para que quede delante
        if self.pozo:
            surf.blit(self.pozo, (self.pozo_x, self.pozo_y))

        # Botones
        for b in self.buttons:
            b.draw(surf)

        # Narrador
        self.narrator.draw(surf)
