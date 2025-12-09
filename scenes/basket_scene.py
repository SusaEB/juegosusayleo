import pygame
from settings import WIDTH, HEIGHT, PALETTE
from engine.scene import Scene
from engine.ui import Button
from engine.audio import Audio
from engine.narrator import Narrator

class BasketScene(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio
        self.font_btn = pygame.font.SysFont("arial", 26)

        # Fondo inicial de la canasta
        try:
            bg_img = pygame.image.load("assets/images/imagen3canasta.jpeg").convert()
            self.bg = pygame.transform.smoothscale(bg_img, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill(PALETTE["bg"])
            print("No se pudo cargar la imagen de la canasta")

        # Fondo final
        try:
            self.final_bg = pygame.image.load("assets/images/final.jpeg").convert()
            self.final_bg = pygame.transform.smoothscale(self.final_bg, (WIDTH, HEIGHT))
        except:
            self.final_bg = None
            print("No se pudo cargar la imagen final")

        # Luna
        try:
            luna_img = pygame.image.load("assets/images/luna.png").convert_alpha()
            self.hero_width = 100
            self.hero_height = 150
            self.luna = pygame.transform.smoothscale(luna_img, (self.hero_width, self.hero_height))
        except:
            self.luna = None

        self.luna_x = WIDTH // 4
        self.luna_y = HEIGHT - self.hero_height - 50
        self.target_x = self.luna_x
        self.speed = 200

        # Coyar
        try:
            coyar_img = pygame.image.load("assets/images/coyar.png").convert_alpha()
            self.coyar = pygame.transform.smoothscale(coyar_img, (120, 120))
        except:
            self.coyar = None
            print("No se pudo cargar la imagen del coyar")
        self.coyar_x = WIDTH // 2
        self.coyar_y = HEIGHT - 200
        self.coyar_visible = False

        # Collar
        try:
            collar_img = pygame.image.load("assets/images/collae1.png").convert_alpha()
            self.collar = pygame.transform.smoothscale(collar_img, (60, 60))
        except:
            self.collar = None
            print("No se pudo cargar la imagen del collar")
        self.collar_x = WIDTH // 2 + 50
        self.collar_y = HEIGHT - 150
        self.collar_visible = False
        self.collar_scale = 1.0

        # Temporizador para mostrar el coyar
        self.timer = 0.0
        self.delay = 2.0  # segundos antes de que aparezca

        # Narrador
        self.narrator = Narrator(pygame.font.SysFont("arial", 24))
        self.narrator.say("Luna llegó a la canasta...")

        # Botón de finalizar historia (invisible al inicio)
        btn_w, btn_h = 200, 50
        self.finish_button = Button(
            rect=pygame.Rect(WIDTH - btn_w - 50, HEIGHT - 80, btn_w, btn_h),
            text="Finalizar historia",
            font=self.font_btn,
            on_click=self.show_final
        )
        self.buttons = []  # al inicio ningún botón visible

        # Estado final
        self.final_scene = False
        self.zoom = 1.0  # Para acercamiento de la cámara

    def on_enter(self):
        print("Entrando a BasketScene")
        self.audio.play_ambience()

    def show_final(self):
        """Se activa cuando el jugador hace click en finalizar"""
        self.final_scene = True
        self.collar_visible = True
        self.zoom = 1.0
        self.narrator.say("¡Luna recuperó su collar y está feliz!")

        # Ocultar botón para no hacer click otra vez
        self.buttons = []

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.target_x = event.pos[0] - self.hero_width // 2
        for b in self.buttons:
            b.handle_event(event)

    def update(self, dt):
        # Movimiento de Luna
        if self.luna_x < self.target_x:
            self.luna_x += self.speed * dt
            if self.luna_x > self.target_x:
                self.luna_x = self.target_x
        elif self.luna_x > self.target_x:
            self.luna_x -= self.speed * dt
            if self.luna_x < self.target_x:
                self.luna_x = self.target_x

        # Mostrar el coyar después del delay
        self.timer += dt
        if not self.coyar_visible and self.timer >= self.delay:
            self.coyar_visible = True
            self.collar_visible = True
            self.narrator.say("¡Mirá! Ahí está el coyar con su collar.")
            self.buttons.append(self.finish_button)  # hacer visible el botón

        # Zoom dramático en la escena final
        if self.final_scene:
            if self.zoom < 2.0:  # zoom hasta 2x
                self.zoom += dt
            if self.collar_visible:
                self.collar_scale += dt * 0.5  # agranda el collar

        self.narrator.update(dt)

    def draw(self):
        surf = self.manager.screen

        # Dibujar fondo según si es final o no
        if self.final_scene and self.final_bg:
            scaled_w = int(WIDTH * self.zoom)
            scaled_h = int(HEIGHT * self.zoom)
            scaled_bg = pygame.transform.smoothscale(self.final_bg, (scaled_w, scaled_h))
            offset_x = (scaled_w - WIDTH) // 2
            offset_y = (scaled_h - HEIGHT) // 2
            surf.blit(scaled_bg, (-offset_x, -offset_y))
        else:
            surf.blit(self.bg, (0, 0))

        # Dibujar Luna
        if self.luna:
            surf.blit(self.luna, (self.luna_x, self.luna_y))

        # Dibujar Coyar
        if self.coyar_visible and self.coyar:
            surf.blit(self.coyar, (self.coyar_x, self.coyar_y))

        # Dibujar collar
        if self.collar_visible and self.collar:
            scaled_size = int(60 * self.collar_scale)
            collar_img = pygame.transform.smoothscale(self.collar, (scaled_size, scaled_size))
            collar_x = self.luna_x + self.hero_width // 2 - scaled_size // 2
            collar_y = self.luna_y + 50 - scaled_size // 2
            surf.blit(collar_img, (collar_x, collar_y))

        # Dibujar botones
        for b in self.buttons:
            b.draw(surf)

        # Dibujar narrador
        self.narrator.draw(surf)
