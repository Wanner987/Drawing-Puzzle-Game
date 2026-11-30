import pygame
from .scene import Scene
from ..UI.button import ImageButton
from ..UI.screenElementManager import ScreenElementManager
from ..eventManager import EventManager

def highlight(button: ImageButton):
    pygame.draw.rect(button.screen, "red", button.collisionBox, width=2)

def create_image_elements():
    font = pygame.font.SysFont("Calibri", 25, True, False)
    return {
        # Positions are percentage based and centered on each element.
        "Back Button": {
            "ButtonType" : "ImageButton",
            "surface": font.render("Back", True, "white"),
            "position": (12, 5),
            "scale": 2,
            "can click": True,
            "hovering": highlight,
            "clicked": lambda scene: EventManager.changeScene(scene, "startingScreen"),
        },
        "Test Puzzle Button": {
            "ButtonType" : "ImageButton",
            "surface": font.render("Testing", True, "white"),
            "position": (20, 40),
            "scale": 1,
            "can click": True,
            "hovering": highlight,
            "clicked": lambda scene: EventManager.changeScene(scene, "testPuzzle"),
        },
        "First Puzzle Button": {
            "ButtonType" : "ImageButton",
            "surface": font.render("Puzzle 1", True, "white"),
            "position": (30, 40),
            "scale": 1,
            "can click": True,
            "hovering": highlight,
            "clicked": lambda scene: EventManager.changeScene(scene, "firstPuzzle"),
        },
        "Gravity Puzzle Button": {
            "ButtonType" : "ImageButton",
            "surface": font.render("Puzzle 2", True, "white"),
            "position": (40, 40),
            "scale": 1,
            "can click": True,
            "hovering": highlight,
            "clicked": lambda scene: EventManager.changeScene(scene, "gravityPuzzle"),
        },
    }


class PuzzleSelection(Scene):
    def __init__(self, screen: pygame.Surface, name: str = "puzzleSelection"):
            super().__init__(screen, name)

    def enter(self):
        self.SCREEN.fill("blue")
        self.menu_element_manager = ScreenElementManager(
            self.SCREEN, 
            create_image_elements())
        self.menu_element_manager.enter()

    def update(self, delta=0):
        self.SCREEN.fill("blue")
        self.menu_element_manager.update(self)

    def exit(self):
        self.SCREEN.fill("white")