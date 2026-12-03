import unittest
from unittest.mock import patch

import pygame

from elements.drawing.recognizeDrawing import recognizeDrawing
from elements.drawing.regocnizableShapes import MAX_SHAPE_TRANSPARENCY
from elements.gameLogic.game import Game
from elements.gameLogic.layout import Layout
from elements.gameLogic.physics.physicsObject import PhysicsObject
from elements.gameLogic.wall import Wall
from elements.eventManager import EventManager


class PuzzleIntegrationTests(unittest.TestCase):
    def tearDown(self):
        EventManager.onShapeRecognized.clear()

    def test_layout_game_and_recognizer_share_wall_shape_state(self):
        layout = Layout("testLayout.json")
        player = PhysicsObject(layout.player.position)
        game = Game(
            player,
            layout,
            world_size=(1000, 700),
            green_shape_acceleration=50,
            purple_shape_gravity=50,
            drawn_shape_stroke_width=5,
        )
        shape = recognizeDrawing().recognize(
            [(100, 300), (100, 350), (100, 400)]
        )
        game.currentDrawingColor = (0, 0, 255)

        game.add_recognized_shape(shape)

        blue_wall_points = [
            point
            for wall in layout.walls
            if wall.color == "BLUE"
            for point in wall.wallPoints
        ]
        self.assertTrue(blue_wall_points)
        self.assertTrue(
            all(point.color in ("BLUE", (0, 0, 255)) for point in blue_wall_points)
        )
        self.assertIn(shape, game.drawnShapes)

    def test_circle_recognition_recolors_layout_wall_points(self):
        layout = Layout("bouncePuzzle.json")
        player = PhysicsObject(layout.player.position)
        game = Game(
            player,
            layout,
            world_size=(1000, 700),
            green_shape_acceleration=50,
            purple_shape_gravity=50,
            drawn_shape_stroke_width=5,
        )
        game.currentDrawingColor = (0, 0, 255)
        circle = recognizeDrawing().recognize([
            (500 + 40 * pygame.math.Vector2(1, 0).rotate(angle).x,
             400 + 40 * pygame.math.Vector2(1, 0).rotate(angle).y)
            for angle in range(0, 360, 10)
        ])

        if circle is not None:
            game.add_recognized_shape(circle)

        self.assertIsNotNone(circle)
        self.assertEqual(circle.kind, "circle")
        self.assertGreater(
            sum(
                point.color == (0, 0, 255)
                for wall in layout.walls
                for point in wall.wallPoints
            ),
            0,
        )

    def test_game_update_moves_physics_object_along_recognized_line(self):
        layout = Layout("testLayout.json")
        player = PhysicsObject(layout.player.position)
        game = Game(
            player,
            layout,
            world_size=(1000, 700),
            green_shape_acceleration=250,
            purple_shape_gravity=50,
            drawn_shape_stroke_width=5,
        )
        shape = recognizeDrawing().recognize([(200, 200), (300, 200)])
        shape.color = tuple(pygame.Color("GREEN")[:3])
        game.drawnShapes = [shape]
        player.set_position((250, 205))

        game.update(0.1, tuple(pygame.Color("GREEN")[:3]))

        self.assertGreater(player.velocity.x, 0)

    def test_blue_wall_collision_bounces_after_shape_color_change(self):
        wall = Wall(((0, 0), (30, 0)), "BLUE")
        player = PhysicsObject((5, 0), velocity=(-10, 0))
        player.radius = 5
        game = Game.__new__(Game)
        game.player = player
        game.physics_objects = [player]
        game.layout = type("Layout", (), {"walls": [wall]})()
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

    def test_faded_shape_is_disabled_across_physics_updates(self):
        layout = Layout("testLayout.json")
        player = PhysicsObject((250, 205))
        game = Game(
            player,
            layout,
            world_size=(1000, 700),
            green_shape_acceleration=250,
            purple_shape_gravity=50,
            drawn_shape_stroke_width=5,
        )
        shape = recognizeDrawing().recognize([(200, 200), (300, 200)])
        shape.color = (0, 128, 0)
        shape.transparency = MAX_SHAPE_TRANSPARENCY
        game.drawnShapes = [shape]

        game.physics_update(0.1)

        self.assertEqual(player.velocity, pygame.Vector2())


if __name__ == "__main__":
    unittest.main()
