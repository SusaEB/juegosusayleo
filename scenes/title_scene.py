import pygame
from settings import WIDTH, HEIGHT, PALETTE
from engine.scene_manager import SceneManager, Scene
from engine.ui import Button
from engine.audio import Audio
from engine.narrator import Narrator
from scenes.forest_scene import ForestScene
from game.state import GameState

class TitleScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self.font_title = pygame.font.SysFont("arial", 52)
        self.font_sub = pygame.font.SysFont("arial", 26)
        self.narrator = Narrator(self.font_sub)
        self.audio = Audio()
        self.state = GameState()
        self.buttons = []

        # Fondo del título
        try:
            img = pygame.image.load("assets/images/ending_bg.png").convert()
            self.bg = pygame.transform.smoothscale(img, (WIDTH, HEIGHT))
        except:
            self.bg = None
            print("No se pudo cargar la imagen ending_bg.png")

    def on_enter(self):
        self.audio.play_ambience()
        self.narrator.say("Narrador: Esta es la historia de Luna.")
        self.narrator.say("Narrador: Hoy ha perdido algo muy importante...")
        self.narrator.say("Narrador: Y tú la acompañarás en su búsqueda.")

        btn_w, btn_h = 240, 55
        start_btn = Button(
            rect=(WIDTH // 2 - btn_w // 2, HEIGHT // 2 + 60, btn_w, btn_h),
            text="Comenzar aventura",
            font=self.font_sub,
            on_click=self.go_to_forest
        )
        self.buttons = [start_btn]

    def on_exit(self):
        pass  # evita errores al cambiar de escena

    def go_to_forest(self):
        try:
            self.manager.replace(ForestScene(self.manager, self.state, self.audio))
            print("Cambiando a ForestScene...")
        except Exception as e:
            print("Error al cambiar a ForestScene:", e)

    def handle_event(self, event):
        for b in self.buttons:
            b.handle_event(event, audio=self.audio)

    def update(self, dt):
        self.narrator.update(dt)

    def draw(self):
        surf = self.manager.screen
        if self.bg:
            surf.blit(self.bg, (0, 0))
        else:
            surf.fill(PALETTE["bg"])

        title = self.font_title.render("Luna y el Bosque de las Pistas", True, PALETTE["ink"])
        rect = title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80))
        surf.blit(title, rect)

        for b in self.buttons:
            b.draw(surf)

        self.narrator.draw(surf)
