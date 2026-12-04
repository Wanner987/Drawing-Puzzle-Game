# TicTac Tetris — Architecture & Design

## Overview

This project aims to create a MVP for a puzzle game where the player can draw to interact with the game. Multiple systems will need to be created and managed so that actions and visuals can be properly handled. Drawing and shape recognition is the main system this projects aims to demonstrate 

---

## Architecture

The main components will be:

```text
                  Scene
                    |
       +--------+--------+--------+
       |        |        |        |
     Game      UI      Inputs   Drawing
```

---

**Scene** — State machine that handles what scrips are running

```text
        SceneManager
             |
       +------------+
       |            |     
     MenuScene  GameScene      
```

* **MenuScene** - Main navigation tools for the user. Display information for selecting
* **GameScene** - Central place for game elements and where the user plays the game

---

**Game** — Handles game information

```text
                   Game
                    | 
       +------------+-----------+
       |            |           |
    Physics    Interaction    Layout  
```

* **Physcis** - Handles collision and physics updates(Velocity, bouncing, gravity, etc.)
* **Interaction** - Handles what should happen when some collision or drawing happens.
* **Layout** - Created levels with placements of walls, the player, and the goal

---

**UI/Menu** — Handles what is being displayed on screen, does not handle any logic

```text
             UI
             |
       +------------+
       |            |     
    Buttons      GameUI      
```
* **Buttons** - Placement of clickable screen elements
* **GameUI** - Displays the player, other game elements, and drawings

---

**Inputs** — Manages clickable elements


**Drawing** — Handles mouse drawing and shape recognization 

---

## Design Principles

* **State** — Manage active scripts
* **Observer** - Global event manager that scripts can subscibe to
* **Template** - Scenes inherit from Scene template
* **Builder** - Scenes construct all elements of the game
* **Single Responsibility** — Each component has a clear purpose.
