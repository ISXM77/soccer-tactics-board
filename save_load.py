import json
import os
import subprocess
import sys
import time
import pygame

# The Save As / Open windows come from file_dialog.py, run as a separate program.
# tkinter and pygame crash on macOS if they run in the same program.
DIALOG_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "file_dialog.py")


def _run_dialog(args):
    """Runs file_dialog.py with the given arguments and returns what it prints.
    While the window is open, keeps the pygame window responding."""
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"   # so file names with accents come through correctly
    try:
        process = subprocess.Popen(
            [sys.executable, DIALOG_SCRIPT] + args,
            stdout = subprocess.PIPE,
            stderr = subprocess.PIPE,
            text = True,
            encoding = "utf-8",
            env = env,
        )
    except OSError as error:
        print("Couldn't open the file window:", error)
        return ""

    while process.poll() is None:
        pygame.event.pump()   # without this, the board shows as "Not Responding"
        time.sleep(0.05)
    output, errors = process.communicate()

    # Ignore any clicks or key presses on the board while the window was open
    pygame.event.clear([pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.KEYDOWN, pygame.KEYUP])

    if process.returncode != 0:
        print("The file window had a problem:")
        print(errors)
        return ""
    return output.rstrip("\r\n")


def _folder_and_name(path):
    if path:
        return os.path.dirname(path), os.path.basename(path)
    return "", ""


def ask_save_path(current_path = None):
    """Shows a Save As window. Returns the chosen path, or "" if the user cancels."""
    folder, name = _folder_and_name(current_path)
    return _run_dialog(["save", folder, name])


def ask_open_path(current_path = None):
    """Shows an Open window. Returns the chosen path, or "" if the user cancels."""
    folder, name = _folder_and_name(current_path)
    return _run_dialog(["open", folder])


def ask_png_path(suggested_path = None):
    """Shows a Save As window for a picture. Returns the chosen path, or "" if cancelled."""
    folder, name = _folder_and_name(suggested_path)
    if not name:
        name = "tactics.png"
    return _run_dialog(["png", folder, name])


def _show_error(title, message):
    _run_dialog(["error", title, message])


def save_board(board, path):
    """Writes the board to a JSON file. Returns True if it worked."""
    try:
        with open(path, "w") as file:
            json.dump(board.to_dict(), file, indent = 2)
        return True
    except OSError as error:
        _show_error("Couldn't save", str(error))
        return False


def export_png(picture, path):
    """Saves a picture (a pygame Surface) as an image file. Returns True if it worked."""
    try:
        pygame.image.save(picture, path)
        return True
    except (pygame.error, OSError) as error:
        _show_error("Couldn't export", str(error))
        return False


def load_board(board, path):
    """Reads a JSON file onto the board. Returns True if it worked.
    If the file is broken, the board goes back to how it was before."""
    backup = board.to_dict()
    try:
        with open(path) as file:
            data = json.load(file)
        board.load_dict(data)
        return True
    except (OSError, ValueError, KeyError, IndexError, TypeError) as error:
        board.load_dict(backup)
        _show_error("Couldn't open", os.path.basename(path) + " isn't a valid game plan.\n\n" + str(error))
        return False