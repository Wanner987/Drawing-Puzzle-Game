import math

from .wallPoint import WallPoint
import pygame

class Wall:
    def __init__(self, points : tuple, color : str):
        self.points = points
        self.color = color
        self.point_radius = 15
        self.wallPoints: list[WallPoint] = []
        self.create_wall_points()

    def get_segments(self):
        return [
            (self.points[i], self.points[i + 1])
            for i in range(len(self.points) - 1)
        ]

    def create_wall_points(self):
        self.wallPoints = []
        if not self.points:
            return

        first_point = self.points[0]
        self.wallPoints.append(
            WallPoint(
                (round(first_point[0]), round(first_point[1])),
                self.color,
                self.point_radius,
            )
        )

        for start, end in self.get_segments():
            delta_x = end[0] - start[0]
            delta_y = end[1] - start[1]
            segment_length = math.hypot(delta_x, delta_y)
            if segment_length == 0:
                continue

            steps = math.ceil(segment_length / self.point_radius)
            for step in range(1, steps):
                distance = step * self.point_radius
                position = (
                    round(start[0] + delta_x * distance / segment_length),
                    round(start[1] + delta_y * distance / segment_length),
                )
                self.wallPoints.append(
                    WallPoint(position, self.color, self.point_radius)
                )

            end_position = (round(end[0]), round(end[1]))
            if self.wallPoints[-1].position != end_position:
                self.wallPoints.append(
                    WallPoint(end_position, self.color, self.point_radius)
                )

    def draw(self, targetSurface: pygame.Surface):
        for wall_point in self.wallPoints:
            pygame.draw.circle(
                targetSurface,
                wall_point.color,
                wall_point.position,
                round(wall_point.radius),
            )