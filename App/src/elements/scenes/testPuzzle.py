import math
import pygame
from .scene import Scene
from ..config import Config
from ..gameLogic.physics.physicsObject import PhysicsObject
from ..drawing.drawing import Drawing
from ..eventManager import EventManager

from ..gameLogic.game import Game
from ..UI.gameUI import gameUI
from ..UI.screenElementManager import ScreenElementManager
from ..gameLogic.layout import Layout
from ..drawing.regocnizableShapes import RecognizedShape

ButtonElements = {
    "Change to RED Button": {
        "ButtonType": "Color",
        "color": "RED",
        "size": (36, 36),
        "position": (5, 5),
        "can click": True,
        "clicked": lambda scene: scene.set_drawing_color("RED"),
    },
    "Change to BLUE Button": {
        "ButtonType": "Color",
        "color": "BLUE",
        "size": (36, 36),
        "position": (10, 5),
        "can click": True,
        "clicked": lambda scene: scene.set_drawing_color("BLUE"),
    },
    "Change to YELLOW Button": {
        "ButtonType": "Color",
        "color": "YELLOW",
        "size": (36, 36),
        "position": (15, 5),
        "can click": True,
        "clicked": lambda scene: scene.set_drawing_color("YELLOW"),
    },
    "Change to PURPLE Button": {
        "ButtonType": "Color",
        "color": "PURPLE",
        "size": (36, 36),
        "position": (20, 5),
        "can click": True,
        "clicked": lambda scene: scene.set_drawing_color("PURPLE"),
        },
    "Change to ORANGE Button": {
        "ButtonType": "Color",
        "color": "ORANGE",
        "size": (36, 36),
        "position": (25, 5),
        "can click": True,
        "clicked": lambda scene: scene.set_drawing_color("ORANGE"),
        },
    "Change to GREEN Button": {
        "ButtonType": "Color",
        "color": "GREEN",
        "size": (36, 36),
        "position": (30, 5),
        "can click": True,
        "clicked": lambda scene: scene.set_drawing_color("GREEN"),
        },
    "Change to BLACK Button": {
        "ButtonType": "Color",
        "color": "BLACK",
        "size": (36, 36),
        "position": (35, 5),
        "can click": True,
        "clicked": lambda scene: scene.set_drawing_color("BLACK"),
        },
}


class TestPuzzle(Scene):
    def __init__(self, screen, name = "default"):
        super().__init__(screen, name)

    def enter(self):
        self.SCREEN.fill("white")
        self.physicsObject = PhysicsObject((0, 0), 1, (0,0), 100)
        EventManager.onShapeRecognized.append(self.moveObject)

        self.layout = Layout("testLayout.json")
        self.game = Game(self.physicsObject, self.layout)
        self.UI = gameUI(self.game, self.SCREEN)
        self.drawingSurface = self.UI.drawingSurface
        self.drawing = Drawing(self.drawingSurface, 5)
        self.screenElementManager = ScreenElementManager(
            self.SCREEN,
            ButtonElements,
        )
        self.screenElementManager.enter()

    def update(self, delta=0):
        self.SCREEN.fill((255, 255, 255))
        for event in pygame.event.get():
            self.drawing.drawUpdate(event)
        
        self.game.update(delta, self.drawing.color)
        self.UI.update()
        self.screenElementManager.update(self)

        

    def exit(self):
        EventManager.onShapeRecognized.remove(self.moveObject)

    def moveObject(self, shape: RecognizedShape):
        if shape.kind != "line" or shape.direction is None:
            return

        angle = math.radians(shape.direction)
        force = pygame.Vector2(math.cos(angle), math.sin(angle)) * 10
        self.drawingSurface.clear()
        self.physicsObject.apply_force(force)

    def set_drawing_color(self, color: str):
        self.drawing.color = tuple(pygame.Color(color)[:3])
        self.game.set_drawing_color(self.drawing.color)