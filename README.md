# Soccer Tactics Board

An interactive soccer tactics board made with Python and Pygame (pygame-ce). Set up formations, drag players into place, draw runs and passes, and build a play step by step with frames that animate from one to the next. Game plans save to a file, so a coach can prepare several of them ahead of a match.

![The Soccer Tactics Board with a build-up play drawn on it](screenshot.png)

## Features

- **Full pitch** drawn to real proportions (105 × 68 m) with every marking
- **Two teams of 11** with jersey numbers, names, and position labels (can be shown or hidden)
- **10 preset formations** that snap into place: 4-4-2, 4-3-3, 5-3-2, 3-5-2, 4-2-3-1, 3-4-2-1, 4-2-2-2, 3-2-4-1, 4-1-4-1, 4-2-1-3
- **Attack / Neutral / Defend** buttons that move a whole team up or back the pitch
- **Drag players and the ball** anywhere on the pitch
- **Drawing tools**: run arrows, dashed pass arrows, lines, and shaded zones for pressing areas
- **Frames**: build a play one step at a time. Players glide to their new spots, drawings fade in and out, and **Play** animates the whole sequence
- **Save and open** game plans, and **export a PNG** picture of any frame
- **Six team colors**, a resizable window, and fullscreen
- A **help screen** listing every control (the **?** button)
- Works on **Windows and macOS**

## Requirements

We built and tested the board with **Python 3.15.0** and **pygame-ce 2.5.8**.

- **Python 3** from [python.org](https://www.python.org/downloads/)
- **pygame-ce** (Pygame Community Edition). It's a different package from the `pygame`, but the code uses it the same (`import pygame`). Don't install both, because they overwrite each other. If you already have the original, remove it first with `pip uninstall pygame`.
- **tkinter**, used for the Save and Open windows. It comes with Python from python.org.

## Installing and running

**Windows**

```
git clone https://github.com/ISXM77/soccer-tactics-board.git
cd soccer-tactics-board
python -m pip install pygame-ce
python main.py
```

**macOS**

```
git clone https://github.com/ISXM77/soccer-tactics-board.git
cd soccer-tactics-board
python3 -m pip install pygame-ce
python3 main.py
```

Always run `main.py`. The other files are parts of the program and don't run on their own.

## Quick start

1. Pick a formation for each team. Home is on the left panel and away is on the right.
2. With the **Move** tool, drag players and the ball where you want them.
3. Right-click a player to change their number, or Shift + right-click to type a name.
4. Pick **Run**, **Pass**, **Line**, or **Zone** and drag on the pitch to draw.
5. Click **Add** to make the next step of the play, then move players and draw again.
6. Press **Play** to watch the steps, **Save** to keep the plan, or **Export PNG** for a picture.

Press **?** at any time to see every control.

## Controls

On a Mac, use **Cmd** wherever **Ctrl** appears. 
On a trackpad, right-click by clicking with two fingers.

**Players and ball**

| Control | What it does |
|---|---|
| Drag (Move tool) | Move a player or the ball |
| Formation buttons | Put a team in that formation |
| Attack / Neutral / Defend | Move the whole team up or back |
| Color squares | Change a team's color (a crossed-out color is being used by the other team) |
| Right-click a player | Type a new number, then press Enter |
| Shift + right-click a player | Type a name, then press Enter |
| Esc | Cancel typing a number or name |
| Role / Name | Show or hide the labels |

**Drawing**

| Control | What it does |
|---|---|
| Run / Pass | Solid arrow / dashed arrow |
| Line / Zone | Straight line / shaded circle |
| Drag on the pitch | Draw with the selected tool |
| Right-click a drawing | Delete it |
| Undo or Ctrl+Z | Remove the last drawing |
| Clear | Remove every drawing in the current frame |

**Frames**

| Control | What it does |
|---|---|
| Add | Copy the current frame (without drawings) as the next step |
| Delete | Remove the current frame |
| < > or Left / Right arrow keys | Go to the previous or next frame |
| Play or Space | Step through every frame |
| Click anywhere | Stop playing |

**Files and window**

| Control | What it does |
|---|---|
| Save or Ctrl+S | Save the plan with all its frames |
| Open or Ctrl+O | Open a saved plan |
| Export PNG or Ctrl+E | Save a picture of the current frame |
| F11 or Ctrl+F (Cmd+F on a Mac) | Fullscreen on or off |
| ? or F1 | Show or hide the help screen |

## Frames

A frame is one step of a play. Each frame keeps its own:

- player and ball positions
- formation and Attack / Neutral / Defend setting for each team
- drawings

Team colors, jersey numbers, and names are the same in every frame, so changing one changes it everywhere.

**Add** copies the frame you're on, without its drawings, so you can move players and draw the next step. **Play** shows each frame for 1.5 seconds and stops on the last one. If you're already on the last frame, it starts from frame 1. **Undo** and **Clear** only affect the frame you're on, and **Export PNG** saves a picture of it.

## Game plan files

Plans are saved as `.json` files that hold every frame and the frame that was showing. Two examples come with the project:

- `target_man.json`, a six-frame build-up play
- `example_plan.json`, a plan saved before frames existed. Older files like this open as a single frame.

Positions in the file are in meters: `x` runs 0–105 along the pitch from the home team's goal line, and `y` runs 0–68 across it.

## Project files

| File | What it does |
|---|---|
| `main.py` | Starts the program, opens the window, handles fullscreen, and scales the board to fit the window |
| `settings.py` | Sizes, colors, speeds, and other settings in one place |
| `board.py` | The board itself: clicks and keys, frames, saving and opening, export, and drawing everything |
| `pitch.py` | Draws the pitch and converts meters to screen positions |
| `team.py` | A team of 11: formations, Attack / Neutral / Defend, and colors |
| `player.py` | One player: number, name, role label, and smooth movement |
| `formations.py` | The 10 preset formations (each player's position and role) |
| `annotations.py` | Run and pass arrows, lines, and zones |
| `icons.py` | The ball |
| `ui.py` | The side panels and the buttons along the bottom |
| `help_screen.py` | The help screen |
| `frames.py` | Turns frames into save-file data and back, and opens older files |
| `save_load.py` | Saving, opening, PNG export, and error messages |
| `file_dialog.py` | The Save and Open windows |

## How it works

- **Positions are in meters**, not pixels. `Pitch.to_screen` converts them when drawing, so the same plan works at any size.
- **Everything is drawn on a 1920 × 1080 canvas** that is scaled to fit the window, so the layout looks the same on every screen. Sizes in the code were first designed at 1280 × 720, and `px()` in `settings.py` scales them up.
- **Smooth movement**: each player has a real position and a drawn position. The drawn one moves part of the way toward the real one every frame (`MOVE_SPEED`).
- **Save and Open windows run as a separate program** (`file_dialog.py`), because tkinter and Pygame crash when they run in the same program on macOS.
- **The canvas and exported pictures have no transparency channel**, which keeps text from showing up as white boxes on macOS.

To change how the board behaves, try these values in `settings.py`: `MOVE_SPEED`, `FADE_TIME`, `FRAME_HOLD`, `PHASE_SHIFTS`, and `TEAM_COLORS`.

## Credits

Made by Issa Martinez and Oscar Castellanos.