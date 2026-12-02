import pygame
from settings import APP_NAME, WINDOW_SIZE, FPS
from board import Board

pygame.init()
window = pygame.display.set_mode(WINDOW_SIZE)
pygame.display.set_caption(APP_NAME)
clock = pygame.time.Clock()
board = Board(WINDOW_SIZE)

running = True
while running:
    dt = clock.tick(FPS) / 1000   # seconds since the last frame
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        else:
            board.handle_event(event)
    board.update(dt)
    board.draw(window)
    pygame.display.flip()

pygame.quit()