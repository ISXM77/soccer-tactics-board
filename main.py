import pygame
from settings import WINDOW_SIZE, FPS
from board import Board

pygame.init()
window = pygame.display.set_mode(WINDOW_SIZE)
pygame.display.set_caption("Tactics Board Test")
clock = pygame.time.Clock()
board = Board(WINDOW_SIZE)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        else:
            board.handle_event(event)
    board.draw(window)
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()