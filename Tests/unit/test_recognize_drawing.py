import math
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import pygame

from elements.drawing.recognizeDrawing import recognizeDrawing
from elements.drawing.regocnizableShapes import RecognizedShape
from elements.eventManager import EventManager
from elements.UI.gameUI import gameUI
from elements.gameLogic.game import Game
from elements.gameLogic.wallPoint import WallPoint


class RecognizeDrawingTests(unittest.TestCase):
    def setUp(self):
        self.recognizer = recognizeDrawing()
        pygame.font.init()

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

    def test_game_ui_fades_only_recognized_shapes_independently(self):
        class DrawObject:
            def __init__(self, position, color):
                self.position = position
                self.color = color

            def draw(self, target_surface):
                pygame.draw.circle(target_surface, self.color, self.position, 2)

        shape_one = RecognizedShape(
            kind="line",
            points=((10, 10), (20, 10)),
            center=(15, 10),
            bounds=(10, 10, 10, 0),
            color=(0, 0, 0),
        )
        shape_two = RecognizedShape(
            kind="line",
            points=((10, 20), (20, 20)),
            center=(15, 20),
            bounds=(10, 20, 10, 0),
            color=(0, 0, 255),
            transparency=10,
        )
        game = SimpleNamespace(
            player=DrawObject((5, 5), (0, 255, 0)),
            layout=SimpleNamespace(walls=[]),
            goal=DrawObject((25, 25), (255, 255, 0)),
            drawnShapes=[shape_one, shape_two],
            is_won=False,
            is_lost=False,
        )
        ui = gameUI(game, pygame.Surface((30, 30)))

        ui.update()

        self.assertEqual(ui.UISurface.get_at((15, 10)).a, 254)
        self.assertEqual(ui.UISurface.get_at((15, 20)).a, 245)
        self.assertEqual(ui.UISurface.get_at((5, 5)).a, 255)
        self.assertEqual(ui.UISurface.get_at((25, 25)).a, 255)
        self.assertEqual(shape_one.transparency, 1)
        self.assertAlmostEqual(shape_two.transparency, 10 + 1 / 3)

        ui.update()
        ui.update()

        self.assertEqual(ui.UISurface.get_at((15, 10)).a, 252)
        self.assertEqual(ui.UISurface.get_at((15, 20)).a, 244)
        self.assertEqual(ui.UISurface.get_at((5, 5)).a, 255)
        self.assertEqual(ui.UISurface.get_at((25, 25)).a, 255)
        self.assertEqual(shape_one.transparency, 3)
        self.assertAlmostEqual(shape_two.transparency, 11)

    def test_game_conclusion_draws_restart_button_below_result(self):
        game = SimpleNamespace(is_won=True, is_lost=False)
        ui = gameUI(game, pygame.Surface((300, 300)))

        ui.game_conclusion()

        self.assertIsNotNone(ui.restart_button_rect)
        self.assertGreater(ui.restart_button_rect.top, 150)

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

    def test_game_circle_recolors_wall_points_inside_its_radius(self):
        inside_point = WallPoint((15, 10), "RED", 5)
        boundary_point = WallPoint((20, 10), "RED", 5)
        outside_point = WallPoint((21, 10), "RED", 5)
        game = Game.__new__(Game)
        game.currentDrawingColor = (0, 0, 255)
        game.drawnShapes = []
        game.layout = SimpleNamespace(
            walls=[
                SimpleNamespace(
                    wallPoints=[inside_point, boundary_point, outside_point]
                )
            ]
        )
        circle = RecognizedShape(
            kind="circle",
            points=(),
            center=(10, 10),
            bounds=(0, 0, 20, 20),
            radius=10,
        )

        game.add_recognized_shape(circle)

        self.assertEqual(inside_point.color, (0, 0, 255))
        self.assertEqual(boundary_point.color, (0, 0, 255))
        self.assertEqual(outside_point.color, "RED")
        self.assertEqual(circle.color, (0, 0, 255))
        self.assertEqual(game.drawnShapes, [circle])


if __name__ == "__main__":
    unittest.main()
