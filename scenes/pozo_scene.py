import pygame
from settings import WIDTH, HEIGHT, PALETTE
from engine.scene import Scene
from engine.audio import Audio
from engine.narrator import Narrator

class PozoScene(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.manager = manager
        self.state = state
        self.audio = audio

        # Cargar fondo del pozo
        try:
            bg_img = pygame.image.load("assets/images/pozo2.jpg").convert()
            self.bg = pygame.transform.smoothscale(bg_img, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill(PALETTE["bg"])
            print("No se pudo cargar la imagen de fondo del pozo")

        # Narrador
        self.narrator = Narrator(pygame.font.SysFont("arial", 24))
        self.narrator.say("Luna cayó al pozo... ¿qué pasará ahora?")

    def on_enter(self):
        print("Entrando a PozoScene")
        self.audio.play_ambience()

    def handle_event(self, event):
        pass  # se puede agregar interacción si querés

    def update(self, dt):
        self.narrator.update(dt)

    def draw(self):
        surf = self.manager.screen
        # Dibujar fondo
        surf.blit(self.bg, (0, 0))
        # Dibujar narrador
        self.narrator.draw(surf)
