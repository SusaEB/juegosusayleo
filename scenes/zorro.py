import pygame
from settings import WIDTH, HEIGHT, PALETTE
from engine.scene import Scene
from engine.ui import Button
from engine.audio import Audio
from engine.narrator import Narrator
from scenes.basket_scene import BasketScene  # Para cuando ayuda al zorro
from scenes.bridge_puzzle_scene import BridgePuzzleScene  # Para cuando ignora al zorro

class ZorroScene(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.manager = manager
        self.state = state
        self.audio = audio

        # Fondo
        try:
            bg_img = pygame.image.load("assets/images/imagen2zorro.jpeg").convert()
            self.bg = pygame.transform.smoothscale(bg_img, (WIDTH, HEIGHT))
        except Exception:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill(PALETTE["bg"])
            print("No se pudo cargar la imagen del zorro")

        # Luna (protagonista)
        try:
            luna_img = pygame.image.load("assets/images/luna.png").convert_alpha()
            self.hero_width = 100
            self.hero_height = 150
            self.luna = pygame.transform.smoothscale(luna_img, (self.hero_width, self.hero_height))
        except Exception:
            self.luna = None
            print("No se pudo cargar la imagen de Luna")

        # Posición inicial de Luna
        self.luna_x = WIDTH // 4
        self.luna_y = HEIGHT - self.hero_height - 50
        self.target_x = self.luna_x
        self.speed = 200

        # Botones de decisión
        self.font_btn = pygame.font.SysFont("arial", 26)
        btn_w, btn_h = 200, 50
        self.buttons = [
            Button(
                rect=pygame.Rect(WIDTH // 2 - btn_w - 20, HEIGHT - 80, btn_w, btn_h),
                text="Ayudar al zorro",
                font=self.font_btn,
                on_click=self.go_to_basket
            ),
            Button(
                rect=pygame.Rect(WIDTH // 2 + 20, HEIGHT - 80, btn_w, btn_h),
                text="Ignorar al zorro",
                font=self.font_btn,
                on_click=self.ignore_zorro
            )
        ]

        # Narrador para diálogos
        self.narrator = Narrator(pygame.font.SysFont("arial", 24))
        self.dialog_shown = False

    def on_enter(self):
        print("Entrando a ZorroScene")
        self.audio.play_ambience()

    def on_exit(self):
        pass

    def go_to_basket(self):
        """Si ayuda al zorro, avanzar a BasketScene"""
        try:
            print("Ayudando al zorro: avanzando a BasketScene...")
            self.manager.replace(BasketScene(self.manager, self.state, self.audio))
        except Exception as e:
            print("Error al cambiar a BasketScene:", e)

    def ignore_zorro(self):
        """Si ignora al zorro, ir directamente a BridgePuzzleScene"""
        print("Jugador ignoró al zorro. Pasando al rompecabezas del puente...")
        self.manager.replace(BridgePuzzleScene(self.manager, self.state, self.audio))

    def handle_event(self, event):
        # Movimiento de Luna al hacer click
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.target_x = event.pos[0] - self.hero_width // 2
            if not self.dialog_shown:
                self.narrator.say("Zorro: Me lastimé la pata... ¿me ayudas?")
                self.dialog_shown = True

        # Manejar botones
        for b in self.buttons:
            b.handle_event(event)

    def update(self, dt):
        # Movimiento horizontal simple hacia target_x
        if self.luna_x < self.target_x:
            self.luna_x += self.speed * dt
            if self.luna_x > self.target_x:
                self.luna_x = self.target_x
        elif self.luna_x > self.target_x:
            self.luna_x -= self.speed * dt
            if self.luna_x < self.target_x:
                self.luna_x = self.target_x

        self.narrator.update(dt)

    def draw(self):
        surf = self.manager.screen
        surf.blit(self.bg, (0, 0))
        if self.luna:
            surf.blit(self.luna, (self.luna_x, self.luna_y))
        for b in self.buttons:
            b.draw(surf)
        self.narrator.draw(surf)
