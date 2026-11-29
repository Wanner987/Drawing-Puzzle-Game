import math
import unittest
from unittest.mock import patch

import pygame

from elements.drawing.recognizeDrawing import recognizeDrawing
from elements.drawing.regocnizableShapes import RecognizedShape
from elements.eventManager import EventManager
from elements.gameLogic.game import Game


class RecognizeDrawingTests(unittest.TestCase):
    def setUp(self):
        self.recognizer = recognizeDrawing()

    def recognize_with_events(self, points):
        recognized = []
        with patch.object(EventManager, "onShapeRecognized", [recognized.append]):
            shape = self.recognizer.recognize(points)
        return shape, recognized

    def test_recognizes_line_and_emits_shape_with_original_points(self):
        points = [(10, 10), (20, 10), (30, 10)]

        shape, emitted = self.recognize_with_events(points)

        self.assertEqual(shape.kind, "line")
        self.assertAlmostEqual(shape.direction, 0)
        self.assertEqual(shape.points, tuple(points))
        self.assertEqual(emitted, [shape])

    def test_line_direction_is_a_screen_coordinate_angle(self):
        shape, _ = self.recognize_with_events([(0, 0), (10, 10)])

        self.assertEqual(shape.kind, "line")
        self.assertAlmostEqual(shape.direction, 45)

    def test_recognizes_u_shape_and_its_opening_direction(self):
        points = [(0, 0), (0, 10), (5, 20), (10, 10), (10, 0)]

        shape, emitted = self.recognize_with_events(points)

        self.assertEqual(shape.kind, "u")
        self.assertAlmostEqual(shape.direction, 270, delta=1)
        self.assertEqual(emitted, [shape])

    def test_recognizes_circle_and_calculates_center_and_radius(self):
        points = [
            (50 + 30 * math.cos(angle), 40 + 30 * math.sin(angle))
            for angle in (
                index * 2 * math.pi / 64
                for index in range(65)
            )
        ]

        shape, emitted = self.recognize_with_events(points)

        self.assertEqual(shape.kind, "circle")
        self.assertIsNone(shape.direction)
        self.assertAlmostEqual(shape.center[0], 50)
        self.assertAlmostEqual(shape.center[1], 40)
        self.assertAlmostEqual(shape.radius, 30, delta=1)
        self.assertEqual(len(shape.points), len(points))
        self.assertEqual(emitted, [shape])

    def test_ignores_strokes_too_short_to_recognize(self):
        for points in ([], [(1, 1)], [(1, 1), (1, 1)]):
            with self.subTest(points=points):
                shape, emitted = self.recognize_with_events(points)

                self.assertIsNone(shape)
                self.assertEqual(emitted, [])

    def test_draw_renders_line_points_on_target_surface(self):
        target_surface = pygame.Surface((30, 30))
        shape = RecognizedShape(
            kind="line",
            points=((5, 10), (25, 10)),
            center=(15, 10),
            bounds=(5, 10, 20, 0),
            direction=0,
            color=(255, 0, 0),
        )

        shape.draw(target_surface, width=1)

        self.assertEqual(target_surface.get_at((15, 10)), (255, 0, 0, 255))

    def test_draw_renders_circle_from_center_and_radius(self):
        target_surface = pygame.Surface((30, 30))
        shape = RecognizedShape(
            kind="circle",
            points=(),
            center=(15, 15),
            bounds=(10, 10, 10, 10),
            radius=5,
            color=(0, 255, 0),
        )

        shape.draw(target_surface, width=1)

        self.assertEqual(target_surface.get_at((19, 15)), (0, 255, 0, 255))

    def test_game_sets_recognized_shape_color_before_storing_it(self):
        game = Game.__new__(Game)
        game.currentDrawingColor = (0, 0, 255)
        game.drawnShapes = []
        shape = RecognizedShape(
            kind="line",
            points=((5, 10), (25, 10)),
            center=(15, 10),
            bounds=(5, 10, 20, 0),
            direction=0,
        )

        game.add_recognized_shape(shape)

        self.assertEqual(shape.color, (0, 0, 255))
        self.assertEqual(game.drawnShapes, [shape])


if __name__ == "__main__":
    unittest.main()
