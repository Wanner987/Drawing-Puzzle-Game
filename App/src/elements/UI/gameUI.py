from ..gameLogic.game import Game
from ..drawing.drawingSurface import DrawingSurface
from ..drawing.drawing import Drawing
from ..drawing.regocnizableShapes import (
    MAX_SHAPE_TRANSPARENCY,
    NON_BLACK_SHAPE_DURATION_MULTIPLIER,
)
import pygame

class gameUI:
    def __init__(
        self,
        game: Game,
        screen: pygame.Surface,
        non_black_shape_duration_multiplier: int = (
            NON_BLACK_SHAPE_DURATION_MULTIPLIER
        ),
    ):
        if (
            not isinstance(non_black_shape_duration_multiplier, int)
            or non_black_shape_duration_multiplier < 1
        ):
            raise ValueError(
                "non_black_shape_duration_multiplier must be a positive integer"
            )

        self.game = game
        self.screen = screen
        self.non_black_shape_duration_multiplier = (
            non_black_shape_duration_multiplier
        )
        self.UISurface = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        self.shapeSurface = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        self.drawingSurface = DrawingSurface(self.UISurface, self.UISurface.get_size())
        self.conclusionFont = pygame.font.Font(None, 96)
        self.restartFont = pygame.font.Font(None, 40)
        self.restart_button_rect: pygame.Rect | None = None

    def update(self):
        self.UISurface.fill((0, 0, 0, 0))
        self.drawingSurface.draw()
        self.game.player.draw(self.UISurface)
        # draw walls
        for wall in self.game.layout.walls:
            wall.draw(self.UISurface)
        self.game.goal.draw(self.UISurface)

        # Draw recognized shapes
        if self.game.drawnShapes:
            for shape in self.game.drawnShapes:
                self.shapeSurface.fill((0, 0, 0, 0))
                duration_multiplier = (
                    1
                    if shape.color == (0, 0, 0)
                    else self.non_black_shape_duration_multiplier
                )
                shape.transparency = min(
                    shape.transparency + 1 / duration_multiplier,
                    MAX_SHAPE_TRANSPARENCY,
                )
                shape.draw(self.shapeSurface)
                self.shapeSurface.set_alpha(
                    round(MAX_SHAPE_TRANSPARENCY - shape.transparency)
                )
                self.UISurface.blit(self.shapeSurface, (0, 0))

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

        restart_text = self.restartFont.render("Restart", True, "white")
        restart_text_rect = restart_text.get_rect(
            center=(textRect.centerx, textRect.bottom + 42)
        )
        self.restart_button_rect = restart_text_rect.inflate(32, 18)
        pygame.draw.rect(
            self.UISurface,
            (40, 40, 40),
            self.restart_button_rect,
            border_radius=6,
        )
        pygame.draw.rect(
            self.UISurface,
            "white",
            self.restart_button_rect,
            width=2,
            border_radius=6,
        )
        self.UISurface.blit(restart_text, restart_text_rect)