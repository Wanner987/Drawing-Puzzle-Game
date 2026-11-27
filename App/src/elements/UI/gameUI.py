from ..gameLogic.game import Game
import pygame

class gameUI:
    def __init__(self, game : Game):
        self.game = game

    def update(self, targetSurface: pygame.Surface):
        self.game.player.draw(targetSurface)
        for wall in self.game.layout.walls:
            wall.draw(targetSurface)
        self.game.goal.draw(targetSurface)