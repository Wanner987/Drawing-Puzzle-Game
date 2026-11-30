import pygame
from .scene import Scene
from ..config import Config
from ..gameLogic.physics.physicsObject import PhysicsObject
from ..drawing.drawing import Drawing
from ..drawing.recognizeDrawing import recognizeDrawing
from ..eventManager import EventManager

from ..gameLogic.game import Game
from ..UI.gameUI import gameUI
from ..UI.screenElementManager import ScreenElementManager
from ..gameLogic.layout import Layout
from ..drawing.regocnizableShapes import (
    MAX_SHAPE_TRANSPARENCY,
    RecognizedShape,
)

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
    AIR_RESISTANCE = 0.5
    PATH_POINT_COUNT = 32
    PATH_POINT_HOLD_UPDATES = 5
    PATH_ACCELERATION = 50
    PATH_DIRECTION_CHANGE_MULTIPLIER = 5.0
    CIRCLE_PULL_ACCELERATION = 50
    GREEN_SHAPE_ACCELERATION = 2500
    PURPLE_SHAPE_GRAVITY = 100
    DRAWN_SHAPE_STROKE_WIDTH = 5
    NON_BLACK_SHAPE_DURATION_MULTIPLIER = 3

    def __init__(self, screen, name = "default"):
        super().__init__(screen, name)

    def enter(self):
        self.SCREEN.fill("white")
        self.physicsObject = PhysicsObject(
            (0, 0),
            1,
            (0, 0),
            100,
            air_resistance=self.AIR_RESISTANCE,
        )
        EventManager.onShapeRecognized.append(self.moveObject)

        self.layout = Layout("testLayout.json")
        self.game = Game(
            self.physicsObject,
            self.layout,
            world_size=Config.SCREEN_SIZE,
            green_shape_acceleration=self.GREEN_SHAPE_ACCELERATION,
            purple_shape_gravity=self.PURPLE_SHAPE_GRAVITY,
            drawn_shape_stroke_width=self.DRAWN_SHAPE_STROKE_WIDTH,
        )
        self.UI = gameUI(
            self.game,
            self.SCREEN,
            non_black_shape_duration_multiplier=(
                self.NON_BLACK_SHAPE_DURATION_MULTIPLIER
            ),
        )
        self.drawingSurface = self.UI.drawingSurface
        self.drawing = Drawing(self.drawingSurface, 5)
        self.pathPointResampler = recognizeDrawing()
        self.screenElementManager = ScreenElementManager(
            self.SCREEN,
            ButtonElements,
        )
        self.screenElementManager.enter()

    def update(self, delta=0):
        self.SCREEN.fill((255, 255, 255))
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.restart_level()
                return

            if self.game.is_won or self.game.is_lost:
                restart_button = self.UI.restart_button_rect
                if (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                    and restart_button is not None
                    and restart_button.collidepoint(event.pos)
                ):
                    self.restart_level()
                    return
                continue

            self.drawing.drawUpdate(event)
        
        self.game.update(delta, self.drawing.color)
        self.UI.update()
        self.screenElementManager.update(self)

        

    def exit(self):
        EventManager.onShapeRecognized.remove(self.moveObject)
        EventManager.onShapeRecognized.remove(self.game.add_recognized_shape)

    def restart_level(self):
        EventManager.changeScene(self, self.NAME)

    def moveObject(self, shape: RecognizedShape):
        if self.drawing.color != (0, 0, 0):
            return

        if shape.kind == "circle":
            self.physicsObject.clear_path()
            self.physicsObject.add_gravity_well(
                shape.center,
                acceleration=self.CIRCLE_PULL_ACCELERATION,
                duration_updates=MAX_SHAPE_TRANSPARENCY,
            )
        elif shape.points:
            path = self.pathPointResampler.resample_points(
                shape.points,
                n=self.PATH_POINT_COUNT,
            )
            self.physicsObject.follow_along_path(
                path,
                acceleration=self.PATH_ACCELERATION,
                updates_per_point=self.PATH_POINT_HOLD_UPDATES,
                direction_change_multiplier=(
                    self.PATH_DIRECTION_CHANGE_MULTIPLIER
                ),
            )
        else:
            return

        self.drawingSurface.clear()

    def set_drawing_color(self, color: str):
        self.drawing.color = tuple(pygame.Color(color)[:3])
        self.game.set_drawing_color(self.drawing.color)