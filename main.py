import pygame
from settings import WINDOW_SIZE, FPS
from pitch import Pitch

pygame.init()
window = pygame.display.set_mode(WINDOW_SIZE)
pygame.display.set_caption("Tactics Board Test")
clock = pygame.time.Clock()
pitch = Pitch(WINDOW_SIZE)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    pitch.draw(window)
    pygame.display.flip()
    clock.tick(FPS)
    
pygame.quit()