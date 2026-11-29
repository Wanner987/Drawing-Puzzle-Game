from ..gameLogic.game import Game
from ..drawing.drawingSurface import DrawingSurface
from ..drawing.drawing import Drawing
import pygame

class gameUI:
    def __init__(self, game : Game, screen: pygame.Surface):
        self.game = game
        self.screen = screen
        self.UISurface = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        self.drawingSurface = DrawingSurface(self.UISurface, self.UISurface.get_size())
        self.conclusionFont = pygame.font.Font(None, 96)

    def update(self, currentDrawingColor):
        self.drawingSurface.draw()
        self.game.player.draw(self.UISurface)
        # draw walls
        for wall in self.game.layout.walls:
            wall.draw(self.UISurface)
        self.game.goal.draw(self.UISurface)

        # Draw recognized shapes
        if self.game.drawnShapes:
            for shape in self.game.drawnShapes:
                shape.draw(self.UISurface, currentDrawingColor)

        # Win or loss
        if self.game.is_won or self.game.is_lost:
            self.game_conclusion()

        self.screen.blit(self.UISurface, (0,0))

    def game_conclusion(self):
        message = "WON" if self.game.is_won else "LOST"
        color = (0, 150, 0) if self.game.is_won else (200, 0, 0)
        text = self.conclusionFont.render(message, True, color)
        textRect = text.get_rect(center=self.UISurface.get_rect().center)
        self.UISurface.blit(text, textRect)