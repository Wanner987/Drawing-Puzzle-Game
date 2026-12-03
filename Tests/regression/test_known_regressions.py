import unittest
from types import SimpleNamespace

import pygame

from elements.drawing.regocnizableShapes import RecognizedShape
from elements.gameLogic.game import Game
from elements.gameLogic.physics.physicsObject import PhysicsObject
from elements.gameLogic.wall import Wall
from elements.gameLogic.wallPoint import WallPoint
from elements.eventManager import EventManager


class KnownRegressionTests(unittest.TestCase):
    def tearDown(self):
        EventManager.onShapeRecognized.clear()

    def test_bounce_rejects_zero_normal_instead_of_mutating_velocity(self):
        player = PhysicsObject((0, 0), velocity=(3, 4))
        with self.assertRaises(ValueError):
            player.bounce(pygame.Vector2())
        self.assertEqual(player.velocity, pygame.Vector2(3, 4))

    def test_out_of_bounds_loss_checks_body_not_only_center(self):
        game = Game.__new__(Game)
        game.player = PhysicsObject((4, 40))
        game.player.radius = 5
        game.world_size = (100, 80)
        game.goal = SimpleNamespace(
            is_colliding_with=lambda player: False,
            is_goal_reached=False,
        )
        game.layout = SimpleNamespace(walls=[])
        game.is_lost = False
        game.is_won = False

        game.check_game_state()

        self.assertTrue(game.is_lost)

    def test_touching_world_boundary_does_not_cause_loss(self):
        game = Game.__new__(Game)
        game.player = PhysicsObject((5, 40))
        game.player.radius = 5
        game.world_size = (100, 80)
        game.goal = SimpleNamespace(
            is_colliding_with=lambda player: False,
            is_goal_reached=False,
        )
        game.layout = SimpleNamespace(walls=[])
        game.is_lost = False
        game.is_won = False

        game.check_game_state()

        self.assertFalse(game.is_lost)

    def test_black_circle_does_not_recolor_wall_points(self):
        point = WallPoint((10, 10), "RED", 5)
        game = Game.__new__(Game)
        game.currentDrawingColor = (0, 0, 0)
        game.drawnShapes = []
        game.layout = SimpleNamespace(
            walls=[SimpleNamespace(wallPoints=[point])]
        )
        circle = RecognizedShape(
            kind="circle",
            points=(),
            center=(10, 10),
            bounds=(0, 0, 20, 20),
            radius=10,
        )

        game.add_recognized_shape(circle)

        self.assertEqual(point.color, "RED")

    def test_blue_collision_clears_stale_follow_path(self):
        player = PhysicsObject((5, 0), velocity=(-10, 0))
        player.radius = 5
        player.follow_along_path([(5, 0), (20, 0)], acceleration=10)
        wall = Wall(((0, 0), (30, 0)), "BLUE")
        game = Game.__new__(Game)
        game.player = player
        game.physics_objects = [player]
        game.layout = SimpleNamespace(walls=[wall])
        game.collision_manager = __import__(
            "elements.gameLogic.physics.collisionManager",
            fromlist=["collisionManager"],
        ).collisionManager()
        game.drawnShapes = []
        game.collisions = []
        game.green_shape_acceleration = 50
        game.purple_shape_gravity = 50
        game.drawn_shape_stroke_width = 5

        game.physics_update(0)

        self.assertEqual(player.velocity, pygame.Vector2(10, 0))
        self.assertEqual(player._path, [])


if __name__ == "__main__":
    unittest.main()
