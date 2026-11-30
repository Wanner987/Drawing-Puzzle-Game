from dataclasses import dataclass
from typing import Literal

import pygame

Point = tuple[float, float]
Bounds = tuple[float, float, float, float]
Color = tuple[int, int, int]
ShapeKind = Literal["line", "u", "circle"]
# Degrees in screen coordinates: 0 is right and 90 is down.
Direction = float
MAX_SHAPE_TRANSPARENCY = 255
NON_BLACK_SHAPE_DURATION_MULTIPLIER = 3


@dataclass
class RecognizedShape:
    kind: ShapeKind
    points: tuple[Point, ...]
    center: Point
    bounds: Bounds
    direction: Direction | None = None
    radius: float | None = None
    color: Color | None = None
    transparency: float = 0

    def draw(
        self,
        target_surface: pygame.Surface,
        width: int = 5,
    ) -> pygame.Rect:
        if width < 1:
            raise ValueError("width must be at least 1")
        if self.color is None:
            raise ValueError("The shape must have a color before it can be drawn")

        if self.kind == "circle":
            if self.radius is None or self.radius <= 0:
                raise ValueError("A circle must have a positive radius")
            return pygame.draw.circle(
                target_surface,
                self.color,
                (round(self.center[0]), round(self.center[1])),
                max(1, round(self.radius)),
                width,
            )

        if self.kind not in ("line", "u"):
            raise ValueError(f"Unsupported shape kind: {self.kind}")
        if len(self.points) < 2:
            raise ValueError("A line or U-shape must have at least two points")

        points = [(round(x), round(y)) for x, y in self.points]
        return pygame.draw.lines(target_surface, self.color, False, points, width)