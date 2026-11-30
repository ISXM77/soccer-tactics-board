import pygame
import math
pygame.init()
window = pygame.display.set_mode((1280, 720))
pygame.display.set_caption("Tactics Board Test")
WHITE = (255, 255, 255)
SCALE = 10
PITCH_W = 105 * SCALE
PITCH_H = 68 * SCALE
LEFT = (1280 - PITCH_W) // 2
TOP = (720 - PITCH_H) // 2
RIGHT = LEFT + PITCH_W
BOTTOM = TOP + PITCH_H
CENTER = (LEFT + PITCH_W // 2, TOP + PITCH_H // 2)
CORNER_RADIUS = 1 * SCALE
BOX_DEPTH = int(16.5 * SCALE)
BOX_WIDTH = int(40.3 * SCALE)
BOX_TOP = CENTER[1] - BOX_WIDTH // 2
GOALBOX_DEPTH = int(5.5 * SCALE)
GOALBOX_WIDTH = int(18.3 * SCALE)
GOALBOX_TOP = CENTER[1] - GOALBOX_WIDTH // 2
PEN_SPOT_DIST = 11 * SCALE
LEFT_SPOT = (LEFT + PEN_SPOT_DIST, CENTER[1])
RIGHT_SPOT = (RIGHT - PEN_SPOT_DIST, CENTER[1])
PEN_ARC_RADIUS = int(9.15 * SCALE)
PEN_ARC_ANGLE = math.acos(5.5 / 9.15)
GOAL_WIDTH = int(7.32 * SCALE)
GOAL_DEPTH = int(2 * SCALE)
GOAL_TOP = CENTER[1] - GOAL_WIDTH // 2

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    window.fill((34, 139, 34))
    pygame.draw.line(window, WHITE, (LEFT, TOP), (RIGHT, TOP), 3)
    pygame.draw.line(window, WHITE, (LEFT, BOTTOM), (RIGHT, BOTTOM), 3)
    pygame.draw.line(window, WHITE, (LEFT, TOP), (LEFT, BOTTOM), 3)
    pygame.draw.line(window, WHITE, (RIGHT, TOP), (RIGHT, BOTTOM), 3)
    pygame.draw.line(window, WHITE, (CENTER[0], TOP), (CENTER[0], BOTTOM), 3)
    pygame.draw.circle(window, WHITE, CENTER, int(9.15 * SCALE), 3)
    pygame.draw.circle(window, WHITE, CENTER, 5)
    pygame.draw.circle(window, WHITE, LEFT_SPOT, 5)
    pygame.draw.circle(window, WHITE, RIGHT_SPOT, 5)
    pygame.draw.arc(window, WHITE, (LEFT_SPOT[0] - 1 - PEN_ARC_RADIUS, LEFT_SPOT[1] - PEN_ARC_RADIUS, 2 * PEN_ARC_RADIUS, 2 * PEN_ARC_RADIUS), -PEN_ARC_ANGLE, PEN_ARC_ANGLE, 3)
    pygame.draw.arc(window, WHITE, (RIGHT_SPOT[0] + 1 - PEN_ARC_RADIUS, RIGHT_SPOT[1] - PEN_ARC_RADIUS, 2 * PEN_ARC_RADIUS, 2 * PEN_ARC_RADIUS), math.pi - PEN_ARC_ANGLE, math.pi + PEN_ARC_ANGLE, 3)
    pygame.draw.arc(window, WHITE, (LEFT - CORNER_RADIUS, TOP - CORNER_RADIUS, 2 * CORNER_RADIUS, 2 * CORNER_RADIUS), 3 * math.pi / 2, 2 * math.pi, 2)
    pygame.draw.arc(window, WHITE, (RIGHT - CORNER_RADIUS, TOP - CORNER_RADIUS, 2 * CORNER_RADIUS, 2 * CORNER_RADIUS), math.pi, 3 * math.pi / 2, 2)
    pygame.draw.arc(window, WHITE, (LEFT - CORNER_RADIUS, BOTTOM - CORNER_RADIUS, 2 * CORNER_RADIUS, 2 * CORNER_RADIUS), 0, math.pi / 2, 2)
    pygame.draw.arc(window, WHITE, (RIGHT - CORNER_RADIUS, BOTTOM - CORNER_RADIUS, 2 * CORNER_RADIUS, 2 * CORNER_RADIUS), math.pi / 2, math.pi, 2)
    pygame.draw.rect(window, WHITE, (LEFT - 1, BOX_TOP, BOX_DEPTH, BOX_WIDTH), 3)
    pygame.draw.rect(window, WHITE, (RIGHT + 2 - BOX_DEPTH, BOX_TOP, BOX_DEPTH, BOX_WIDTH), 3)
    pygame.draw.rect(window, WHITE, (LEFT - 1, GOALBOX_TOP, GOALBOX_DEPTH, GOALBOX_WIDTH), 3)
    pygame.draw.rect(window, WHITE, (RIGHT + 2 - GOALBOX_DEPTH, GOALBOX_TOP, GOALBOX_DEPTH, GOALBOX_WIDTH), 3)
    pygame.draw.rect(window, WHITE, (LEFT + 1 - GOAL_DEPTH, GOAL_TOP, GOAL_DEPTH, GOAL_WIDTH), 3)
    pygame.draw.rect(window, WHITE, (RIGHT, GOAL_TOP, GOAL_DEPTH, GOAL_WIDTH), 3)
    pygame.display.flip()

pygame.quit()