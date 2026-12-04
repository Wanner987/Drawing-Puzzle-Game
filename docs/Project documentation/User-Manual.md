# TicTac Tetris — User Manual

## Requirements

* Python
* uv
* Pygame

---

## Installation

Clone the project from github and navigate the terminal to it

```bash
uv venv
uv add pygame
```

---

## Running the Game

Run the game with:

```bash
./run.sh
```
or
```sh
cd App
uv sync --python 3.12 --no-install-project
uv run --python 3.12 --no-sync python src/main.py
```

---

## How to Play

* Select the puzzle you want to play when the game starts
* Notice the black ball, that is the player. You want to get that in the black ring
* Drawing
  * Shape
    * For some colors different shapes mean different interactions
  * Color
    * Black: Control the player physics ball
      * Line: Ball moves along the path of the line
      * Circle: Ball moves towards the circle and the circle acts as a gravity well
    * Blue: Draw circles around walls to make the ball bounce off them
    * Purple: If the ball passes through this line it gains gravity
    * Green: Draw a line and if the ball touches it, it will accelerate in the direction of the line

---

## Other notes

* Restart levels by pressing restart or press "r" on the keyboard
* There is no current way to backtrack to the menu so you will have to rerun the game
* Use the test level to mess around
