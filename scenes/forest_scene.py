import pygame
from settings import WIDTH, HEIGHT, PALETTE
from engine.scene import Scene
from engine.ui import Button
from engine.audio import Audio
from engine.narrator import Narrator
from scenes.zorro import ZorroScene

class ForestScene(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio

        # Fondo
        try:
            bg_img = pygame.image.load("assets/images/fondo1.jpeg").convert()
            self.bg = pygame.transform.smoothscale(bg_img, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill(PALETTE["bg"])
            print("No se pudo cargar la imagen del bosque")

        # Luna
        try:
            luna_img = pygame.image.load("assets/images/luna.png").convert_alpha()
            self.hero_width = 100
            self.hero_height = 150
            self.luna = pygame.transform.smoothscale(luna_img, (self.hero_width, self.hero_height))
        except:
            self.luna = None

        self.luna_x = WIDTH // 2 - self.hero_width // 2
        self.luna_y = HEIGHT - self.hero_height - 50
        self.target_x = self.luna_x
        self.speed = 200

        # Botón para avanzar a ZorroScene
        btn_w, btn_h = 200, 50
        self.buttons = [
            Button(
                rect=pygame.Rect(WIDTH - btn_w - 50, HEIGHT - 80, btn_w, btn_h),
                text="Seguir camino",
                font=pygame.font.SysFont("arial", 26),
                on_click=self.go_to_zorro
            )
        ]

        # Narrador
        self.narrator = Narrator(pygame.font.SysFont("arial", 24))
        self.story_started = False

    def on_enter(self):
        print("Entrando al bosque")
        self.audio.play_ambience()
        # Contar la historia de Luna
        if not self.story_started:
            self.narrator.say("Narrador: Esta es Luna, una pequeña chica curiosa y valiente.")
            self.narrator.say("Narrador: Hoy ha perdido algo muy importante: su collar especial.")
            self.narrator.say("Narrador: Este collar no solo es bonito, sino que tiene un gran valor para ella.")
            self.narrator.say("Narrador: Ahora Luna necesita tu ayuda para recuperarlo.")
            self.narrator.say("Narrador: guiala hacia el camino haciendo click.")
            self.story_started = True

    def on_exit(self):
        pass

    def go_to_zorro(self):
        try:
            self.manager.replace(ZorroScene(self.manager, self.state, self.audio))
            print("Cambiando a ZorroScene...")
        except Exception as e:
            print("Error al cambiar a ZorroScene:", e)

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

        # Actualizar narrador
        self.narrator.update(dt)

    def draw(self):
        surf = self.manager.screen
        surf.blit(self.bg, (0, 0))
        if self.luna:
            surf.blit(self.luna, (self.luna_x, self.luna_y))
        # Dibujar botones
        for b in self.buttons:
            b.draw(surf)
        # Dibujar historia en la parte superior
        self.narrator.draw(surf)
