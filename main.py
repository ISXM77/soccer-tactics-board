import pygame
from settings import WINDOW_SIZE, FPS
from pitch import Pitch
from player import Player

pygame.init()
window = pygame.display.set_mode(WINDOW_SIZE)
pygame.display.set_caption("Tactics Board Test")
clock = pygame.time.Clock()
pitch = Pitch(WINDOW_SIZE)
test = Player(10, (200, 30, 30))
test.x, test.y = 52.5, 34

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    pitch.draw(window)
    test.draw(window, pitch)
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()