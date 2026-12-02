import sys
import pygame
from settings import APP_NAME, CANVAS_SIZE, FPS
from board import Board

# On Windows, use the screen's real pixels. Without this, display scaling
# (like 125% or 150%) makes Windows stretch the window and everything looks blurry.
if sys.platform == "win32":
    try:
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass

pygame.init()


def starting_window_size():
    """The biggest 16:9 window that fits comfortably on the screen, up to the canvas size."""
    screen_w, screen_h = pygame.display.get_desktop_sizes()[0]
    scale = min(screen_w * 0.85 / CANVAS_SIZE[0], screen_h * 0.85 / CANVAS_SIZE[1], 1)
    return (int(CANVAS_SIZE[0] * scale), int(CANVAS_SIZE[1] * scale))


def canvas_area():
    """Where the canvas goes in the window: as large as fits, same shape, centered."""
    window_w, window_h = pygame.display.get_surface().get_size()
    scale = min(window_w / CANVAS_SIZE[0], window_h / CANVAS_SIZE[1])
    width = int(CANVAS_SIZE[0] * scale)
    height = int(CANVAS_SIZE[1] * scale)
    return pygame.Rect((window_w - width) // 2, (window_h - height) // 2, width, height)


def to_canvas(pos):
    """Converts a mouse position in the window to the matching spot on the canvas."""
    area = canvas_area()
    x = (pos[0] - area.x) * CANVAS_SIZE[0] / max(area.width, 1)
    y = (pos[1] - area.y) * CANVAS_SIZE[1] / max(area.height, 1)
    return (int(x), int(y))


def toggle_fullscreen():
    global fullscreen
    fullscreen = not fullscreen
    if fullscreen:
        pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        pygame.display.set_mode(window_size, pygame.RESIZABLE)


window_size = starting_window_size()
pygame.display.set_mode(window_size, pygame.RESIZABLE)
pygame.display.set_caption(APP_NAME)
# The board is drawn here at full size every frame. The canvas is made without an
# alpha (transparency) channel: on macOS the default surface has one, which breaks
# text and the see-through fades between frames.
canvas = pygame.Surface(CANVAS_SIZE, 0, 32, (0xFF0000, 0x00FF00, 0x0000FF, 0))
clock = pygame.time.Clock()
board = Board(CANVAS_SIZE)
fullscreen = False

running = True
while running:
    dt = clock.tick(FPS) / 1000   # seconds since the last frame
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and (event.key == pygame.K_F11 or
                (event.key == pygame.K_f and event.mod & (pygame.KMOD_CTRL | pygame.KMOD_META))):
            toggle_fullscreen()
        else:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
                # The board works in canvas positions, not window positions
                event = pygame.event.Event(event.type, {**event.dict, "pos": to_canvas(event.pos)})
            board.handle_event(event)

    board.update(dt)
    board.draw(canvas)

    window = pygame.display.get_surface()
    area = canvas_area()
    window.fill((0, 0, 0))   # black bars if the window isn't 16:9
    if area.size == CANVAS_SIZE:
        window.blit(canvas, area)
    elif area.width > 0 and area.height > 0:
        window.blit(pygame.transform.smoothscale(canvas, area.size), area)
    pygame.display.flip()

pygame.quit()