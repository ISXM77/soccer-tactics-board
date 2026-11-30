import pygame
from settings import WINDOW_SIZE, FPS, HOME_COLOR, AWAY_COLOR
from pitch import Pitch
from player import Player
from team import Team

pygame.init()
window = pygame.display.set_mode(WINDOW_SIZE)
pygame.display.set_caption("Tactics Board Test")
clock = pygame.time.Clock()
pitch = Pitch(WINDOW_SIZE)
home = Team(HOME_COLOR, "left", "4-4-2")
away = Team(AWAY_COLOR, "right", "4-4-2")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    pitch.draw(window)
    home.draw(window, pitch)
    away.draw(window, pitch)
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()