import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox

FILE_TYPES = [("Game plan", "*.json"), ("All files", "*.*")]


def _hidden_window():
    """tkinter needs a main window before it can show a dialog. This one stays hidden."""
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)   # open the dialog in front of the pygame window
    return root


def _folder_and_name(path):
    if path:
        return os.path.dirname(path), os.path.basename(path)
    return "", ""


def ask_save_path(current_path = None):
    """Shows a Save As window. Returns the chosen path, or "" if the user cancels."""
    folder, name = _folder_and_name(current_path)
    root = _hidden_window()
    path = filedialog.asksaveasfilename(
        parent = root,
        title = "Save game plan",
        defaultextension = ".json",
        filetypes = FILE_TYPES,
        initialdir = folder,
        initialfile = name,
    )
    root.destroy()
    return path


def ask_open_path(current_path = None):
    """Shows an Open window. Returns the chosen path, or "" if the user cancels."""
    folder, name = _folder_and_name(current_path)
    root = _hidden_window()
    path = filedialog.askopenfilename(
        parent = root,
        title = "Open game plan",
        filetypes = FILE_TYPES,
        initialdir = folder,
    )
    root.destroy()
    return path


def _show_error(title, message):
    root = _hidden_window()
    messagebox.showerror(title, message, parent = root)
    root.destroy()


def save_board(board, path):
    """Writes the board to a JSON file. Returns True if it worked."""
    try:
        with open(path, "w") as file:
            json.dump(board.to_dict(), file, indent = 2)
        return True
    except OSError as error:
        _show_error("Couldn't save", str(error))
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