"""Shows a Save As, Open, or error window using tkinter.

save_load.py runs this file as its own separate program, so tkinter
never runs in the same process as pygame. On macOS, using both in one
program crashes, because each one tries to take over the app.

It prints the chosen file path (or nothing if cancelled) for save_load.py to read.
"""
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

FILE_TYPES = [("Game plan", "*.json"), ("All files", "*")]


def main():
    kind = sys.argv[1]

    # tkinter needs a main window before it can show a dialog. This one stays hidden.
    root = tk.Tk()

    if sys.platform == "darwin":
        root.geometry("1x1+200+100")
        root.attributes("-alpha", 0.0)
        root.update()
        root.lift()
        root.focus_force()
    else:
        root.withdraw()
    root.attributes("-topmost", True)   # open in front of the pygame window
    root.update()

    result = ""
    if kind == "save":
        result = filedialog.asksaveasfilename(
            parent = root,
            title = "Save game plan",
            defaultextension = ".json",
            filetypes = FILE_TYPES,
            initialdir = sys.argv[2],
            initialfile = sys.argv[3],
        )
    elif kind == "open":
        result = filedialog.askopenfilename(
            parent = root,
            title = "Open game plan",
            filetypes = FILE_TYPES,
            initialdir = sys.argv[2],
        )
    elif kind == "png":
        result = filedialog.asksaveasfilename(
            parent = root,
            title = "Export picture",
            defaultextension = ".png",
            filetypes = [("PNG image", "*.png")],
            initialdir = sys.argv[2],
            initialfile = sys.argv[3],
        )
    elif kind == "error":
        messagebox.showerror(sys.argv[2], sys.argv[3], parent = root)

    root.destroy()
    print(result or "")


if __name__ == "__main__":
    main()