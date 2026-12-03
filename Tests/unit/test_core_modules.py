import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

import pygame

from elements.drawing.drawing import Drawing
from elements.drawing.drawingSurface import DrawingSurface
from elements.drawing.recognizeDrawing import recognizeDrawing
from elements.drawing.regocnizableShapes import RecognizedShape
from elements.eventManager import EventManager
from elements.gameLogic.goal import Goal
from elements.gameLogic.layout import Layout
from elements.gameLogic.physics.physicsObject import PhysicsObject
from elements.gameLogic.wall import Wall
from elements.scenes.scene import Scene


class DrawingAndRecognitionTests(unittest.TestCase):
    def setUp(self):
        pygame.display.init()
        pygame.font.init()

    def tearDown(self):
        pygame.display.quit()

    def test_resample_preserves_endpoints_and_requested_sample_count(self):
        recognizer = recognizeDrawing()

        points = recognizer.resample_points([(0, 0), (10, 0), (10, 10)], 5)

        self.assertEqual(points[0], (0.0, 0.0))
        self.assertEqual(points[-1], (10.0, 10.0))
        self.assertEqual(len(points), 5)

    def test_resample_removes_duplicate_consecutive_points(self):
        points = recognizeDrawing().resample_points(
            [(2, 3), (2, 3), (6, 3)],
            3,
        )

        self.assertEqual(points, [(2.0, 3.0), (4.0, 3.0), (6.0, 3.0)])

    def test_resample_rejects_too_few_samples(self):
        with self.assertRaises(ValueError):
            recognizeDrawing().resample_points([(0, 0), (1, 1)], 1)

    def test_resample_empty_and_single_point_strokes(self):
        recognizer = recognizeDrawing()

        self.assertEqual(recognizer.resample_points([], 64), [])
        self.assertEqual(
            recognizer.resample_points([(4, 7)], 3),
            [(4.0, 7.0)] * 3,
        )

    def test_drawing_center_rejects_empty_points(self):
        with self.assertRaises(ValueError):
            recognizeDrawing().drawingCenter([])

    def test_drawing_center_returns_arithmetic_mean(self):
        center = recognizeDrawing().drawingCenter(
            [(0, 0), (10, 0), (10, 10)]
        )

        self.assertEqual(center, (20 / 3, 10 / 3))

    def test_recognized_shape_validates_width_and_color(self):
        shape = RecognizedShape(
            kind="line",
            points=((0, 0), (1, 1)),
            center=(0.5, 0.5),
            bounds=(0, 0, 1, 1),
        )

        with self.assertRaises(ValueError):
            shape.draw(pygame.Surface((10, 10)), width=0)
        with self.assertRaises(ValueError):
            shape.draw(pygame.Surface((10, 10)))

    def test_recognized_shape_rejects_invalid_circle(self):
        shape = RecognizedShape(
            kind="circle",
            points=(),
            center=(5, 5),
            bounds=(0, 0, 10, 10),
            radius=0,
            color=(0, 0, 0),
        )

        with self.assertRaises(ValueError):
            shape.draw(pygame.Surface((10, 10)))

    def test_drawing_surface_clear_outline_and_blit(self):
        target = pygame.Surface((50, 50))
        drawing_surface = DrawingSurface(
            target,
            size=(20, 20),
            position=(5, 5),
        )
        drawing_surface.outline()

        drawing_surface.clear()
        drawing_surface.draw()

        self.assertEqual(drawing_surface.surface.get_at((0, 0)), (255, 255, 255, 255))
        self.assertEqual(target.get_at((5, 5)), (255, 255, 255, 255))

    def test_drawing_can_be_disabled_and_reenabled(self):
        drawing_surface = DrawingSurface(pygame.Surface((50, 50)))
        drawing = Drawing(drawing_surface)

        drawing.deactivateDrawing()
        drawing.drawUpdate(pygame.event.Event(pygame.MOUSEBUTTONDOWN))

        self.assertFalse(drawing._is_drawing)

        drawing.activateDrawing()
        drawing.deactivateRecognition()

        self.assertTrue(drawing._is_drawing)
        self.assertFalse(drawing._is_recognizing)

        drawing.activateRecognition()
        self.assertTrue(drawing._is_recognizing)


class LayoutWallAndGoalTests(unittest.TestCase):
    def test_layout_loads_valid_player_walls_and_goal(self):
        layout = Layout("testLayout.json")

        self.assertEqual(layout.player.position, (500, 500))
        self.assertEqual(layout.player.color, "BLACK")
        self.assertEqual(len(layout.walls), 3)
        self.assertEqual(layout.goal.position, (600, 150))

    def test_layout_rejects_invalid_player_color(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            path.write_text(json.dumps({
                "player": {
                    "start position": [10, 10],
                    "start color": "PINK",
                },
                "walls": [],
                "goal": {"position": [20, 20]},
            }), encoding="utf-8")

            with self.assertRaises(ValueError):
                Layout(path)

    def test_layout_rejects_invalid_wall_color(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            path.write_text(json.dumps({
                "player": {
                    "start position": [10, 10],
                    "start color": "BLACK",
                },
                "walls": [{
                    "color": "PINK",
                    "points": [[0, 0], [10, 10]],
                }],
                "goal": {"position": [20, 20]},
            }), encoding="utf-8")

            with self.assertRaises(ValueError):
                Layout(path)

    def test_wall_generates_points_along_and_at_end_of_segment(self):
        wall = Wall(((0, 0), (30, 0)), "RED")

        self.assertIn((0, 0), [point.position for point in wall.wallPoints])
        self.assertIn((30, 0), [point.position for point in wall.wallPoints])
        self.assertGreaterEqual(len(wall.wallPoints), 3)
        self.assertTrue(all(point.color == "RED" for point in wall.wallPoints))

    def test_wall_handles_empty_and_zero_length_segments(self):
        empty_wall = Wall((), "RED")
        repeated_wall = Wall(((5, 5), (5, 5)), "BLUE")

        self.assertEqual(empty_wall.wallPoints, [])
        self.assertEqual(
            [point.position for point in repeated_wall.wallPoints],
            [(5, 5)],
        )

    def test_goal_uses_combined_player_and_goal_collision_radii(self):
        goal = Goal((20, 20))
        player = PhysicsObject((20, 20))
        player.radius = 5

        self.assertTrue(goal.is_colliding_with(player))
        player.set_position((50, 50))
        self.assertFalse(goal.is_colliding_with(player))

    def test_goal_draws_to_target_surface(self):
        target = pygame.Surface((50, 50))
        Goal((25, 25)).draw(target)

        self.assertNotEqual(target.get_at((25, 25)), (0, 0, 0, 0))


class EventAndSceneTests(unittest.TestCase):
    def setUp(self):
        pygame.display.init()

    def tearDown(self):
        pygame.display.quit()

    def test_event_manager_dispatches_shape_callbacks(self):
        callback = Mock()
        shape = RecognizedShape(
            kind="line",
            points=((0, 0), (1, 1)),
            center=(0.5, 0.5),
            bounds=(0, 0, 1, 1),
        )
        EventManager.onShapeRecognized.append(callback)
        try:
            EventManager.shapeRecognized(shape)
        finally:
            EventManager.onShapeRecognized.remove(callback)

        callback.assert_called_once_with(shape)

    def test_event_manager_dispatches_scene_changes(self):
        callback = Mock()
        current = Mock()
        EventManager.onSceneChange.append(callback)
        try:
            EventManager.changeScene(current, "next")
        finally:
            EventManager.onSceneChange.remove(callback)

        callback.assert_called_once_with(current, "next")

    def test_event_manager_quit_callbacks_are_independent(self):
        callback = Mock()
        EventManager.onQuitGame.append(callback)
        try:
            EventManager.quitGame()
        finally:
            EventManager.onQuitGame.remove(callback)

        callback.assert_called_once_with()

    def test_scene_enter_exit_are_available_and_update_requires_implementation(self):
        scene = Scene(pygame.Surface((20, 20)), "test")

        scene.enter()
        scene.exit()
        with self.assertRaises(NotImplementedError):
            scene.update()


if __name__ == "__main__":
    unittest.main()
