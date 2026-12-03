import unittest

from elements.gameLogic.physics.collisionManager import collisionManager
from elements.gameLogic.physics.physicsObject import PhysicsObject
from elements.gameLogic.wall import Wall
from elements.gameLogic.wallPoint import WallPoint


class CollisionManagerTests(unittest.TestCase):
    def test_collision_returns_wall_point_objects(self):
        player = PhysicsObject((15, 0))
        wall = Wall(((0, 0), (45, 0)), "RED")

        collision = collisionManager().check_collision(player, wall)

        self.assertIsNotNone(collision)
        collided_wall, collided_points = collision
        self.assertIs(collided_wall, wall)
        self.assertTrue(collided_points)
        self.assertTrue(
            all(isinstance(point, WallPoint) for point in collided_points)
        )
        self.assertTrue(
            all(point in wall.wallPoints for point in collided_points)
        )

    def test_no_collision_returns_none(self):
        player = PhysicsObject((100, 100))
        wall = Wall(((0, 0), (45, 0)), "RED")

        self.assertIsNone(collisionManager().check_collision(player, wall))


if __name__ == "__main__":
    unittest.main()
