from ..wall import Wall
from ..wallPoint import WallPoint
from .physicsObject import PhysicsObject


class collisionManager:
    def check_collision(
        self, player_object: PhysicsObject, wall: Wall
    ) -> tuple[Wall, list[WallPoint]] | None:
        """Return the wall and each of its points touched by the player."""
        radius_squared = player_object.radius ** 2
        collided_points = [
            wall_point.position
            for wall_point in wall.wallPoints
            if (
                (player_object.position.x - wall_point.position[0]) ** 2
                + (player_object.position.y - wall_point.position[1]) ** 2
                <= radius_squared
            )
        ]

        if not collided_points:
            return None

        return wall, collided_points