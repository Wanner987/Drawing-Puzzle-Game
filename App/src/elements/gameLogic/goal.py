from .physics.physicsObject import PhysicsObject
import pygame

class Goal:
    def __init__(self, position: tuple[int, int]):
        self.position = position
        self.radius = 25
        self.is_goal_reached = False

    def is_colliding_with(self, player_object: PhysicsObject) -> bool:
        """Check whether the player's circle overlaps the goal's circle."""
        distance_x = player_object.position.x - self.position[0]
        distance_y = player_object.position.y - self.position[1]
        combined_radius = player_object.radius + self.radius / 12
        return (
            distance_x ** 2 + distance_y ** 2
            <= combined_radius ** 2
        )

    def draw(self, targetSurface: pygame.Surface):
        pygame.draw.circle(
            targetSurface,
            (0, 0, 0),
            self.position,
            self.radius,
            2,
        )