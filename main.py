import pygame
import sys
from settings import WIDTH, HEIGHT, TITLE, FPS
from engine.scene_manager import SceneManager

# Escenas
from scenes.title_scene import TitleScene

def main():
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    # SceneManager maneja las escenas
    manager = SceneManager(screen)

    # Arrancamos con la escena de título
    manager.push(TitleScene(manager))

    while True:
        dt = clock.tick(FPS) / 1000.0  # tiempo entre frames

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            manager.handle_event(event)

        manager.update(dt)
        manager.draw()
        pygame.display.flip()

if __name__ == "__main__":
    main()
