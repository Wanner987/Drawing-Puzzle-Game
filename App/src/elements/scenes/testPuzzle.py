import math
import pygame
from .scene import Scene
from ..config import Config
from ..gameLogic.physics.physicsObject import PhysicsObject
from ..drawing.drawing import Drawing
from ..eventManager import EventManager

from ..gameLogic.game import Game
from ..UI.gameUI import gameUI
from ..gameLogic.layout import Layout
from ..drawing.regocnizableShapes import RecognizedShape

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

    def update(self, delta=0):
        self.SCREEN.fill((255, 255, 255))
        for event in pygame.event.get():
            self.drawing.drawUpdate(event)
        
        self.game.update(delta)
        self.UI.update(self.drawing.color)

        

    def exit(self):
        EventManager.onShapeRecognized.remove(self.moveObject)

    def moveObject(self, shape: RecognizedShape):
        if shape.kind != "line" or shape.direction is None:
            return

        angle = math.radians(shape.direction)
        force = pygame.Vector2(math.cos(angle), math.sin(angle)) * 10
        self.drawingSurface.clear()
        self.physicsObject.apply_force(force)