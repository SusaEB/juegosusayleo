import pygame
from settings import WIDTH, HEIGHT, PALETTE
from engine.scene import Scene
from engine.ui import Button
from engine.audio import Audio
from engine.narrator import Narrator
from scenes.zorro import ZorroScene  # Importa desde la carpeta de la escena del zorro
from game.state import GameState

class ForestScene(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio
        self.font_btn = pygame.font.SysFont("arial", 26)

        # Fondo del bosque
        try:
            bg_img = pygame.image.load("assets/images/imagen1.jpeg").convert()
            self.bg = pygame.transform.smoothscale(bg_img, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill(PALETTE["bg"])
            print("No se pudo cargar la imagen del bosque, usando fondo sólido")

        # Luna (protagonista)
        try:
            luna_img = pygame.image.load("assets/images/luna.png").convert_alpha()
            self.hero_width = 100
            self.hero_height = 150
            self.luna = pygame.transform.smoothscale(luna_img, (self.hero_width, self.hero_height))
        except:
            self.luna = None
            print("No se pudo cargar la imagen de Luna")

        # Posición inicial de Luna
        self.luna_x = WIDTH // 2 - self.hero_width // 2
        self.luna_y = HEIGHT - self.hero_height - 50
        self.target_x = self.luna_x
        self.speed = 200  # pixeles por segundo

        # Botón para avanzar a la escena del zorro
        btn_w, btn_h = 200, 50
        self.buttons = [
            Button(
                rect=pygame.Rect(WIDTH - btn_w - 50, HEIGHT - 80, btn_w, btn_h),
                text="Seguir camino",
                font=self.font_btn,
                on_click=self.go_to_zorro_scene
            )
        ]

    def on_enter(self):
        print("Entrando al bosque")
        self.audio.play_ambience()

    def go_to_zorro_scene(self):
        """Función segura para cambiar a la escena del zorro"""
        try:
            self.manager.replace(ZorroScene(self.manager, self.state, self.audio))
        except Exception as e:
            print("Error al cambiar a ZorroScene:", e)

    def handle_event(self, event):
        # Movimiento de Luna al hacer click
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.target_x = event.pos[0] - self.hero_width // 2
        # Manejar botones
        for b in self.buttons:
            b.handle_event(event, audio=self.audio)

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

    def draw(self):
        surf = self.manager.screen
        surf.blit(self.bg, (0, 0))
        if self.luna:
            surf.blit(self.luna, (self.luna_x, self.luna_y))
        for b in self.buttons:
            b.draw(surf)
