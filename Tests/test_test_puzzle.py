import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pygame

from elements.eventManager import EventManager

from elements.drawing.regocnizableShapes import MAX_SHAPE_TRANSPARENCY
from elements.scenes.testPuzzle import TestPuzzle


class TestPuzzleMoveObjectTests(unittest.TestCase):
    def setUp(self):
        self.puzzle = TestPuzzle.__new__(TestPuzzle)
        self.puzzle.physicsObject = Mock()
        self.puzzle.drawingSurface = Mock()
        self.puzzle.pathPointResampler = Mock()
        self.puzzle.pathPointResampler.resample_points.return_value = [
            (0, 0),
            (10, 0),
        ]
        self.puzzle.drawing = SimpleNamespace(color=(0, 0, 0))
        self.shape = SimpleNamespace(
            kind="line",
            points=((10, 20), (30, 40)),
            center=(20, 30),
        )

    def test_black_shape_sets_player_path_and_clears_drawing_surface(self):
        self.puzzle.moveObject(self.shape)

        self.puzzle.pathPointResampler.resample_points.assert_called_once_with(
            self.shape.points,
            n=32,
        )
        self.puzzle.physicsObject.follow_along_path.assert_called_once_with(
            [(0, 0), (10, 0)],
            acceleration=50,
            updates_per_point=5,
            direction_change_multiplier=(
                self.puzzle.PATH_DIRECTION_CHANGE_MULTIPLIER
            ),
        )
        self.puzzle.drawingSurface.clear.assert_called_once_with()
        self.puzzle.physicsObject.apply_force.assert_not_called()

    def test_black_circle_adds_gravity_well_instead_of_following_path(self):
        self.shape.kind = "circle"

        self.puzzle.moveObject(self.shape)

        self.puzzle.physicsObject.clear_path.assert_called_once_with()
        self.puzzle.physicsObject.add_gravity_well.assert_called_once_with(
            self.shape.center,
            acceleration=50,
            duration_updates=MAX_SHAPE_TRANSPARENCY,
        )
        self.puzzle.physicsObject.follow_along_path.assert_not_called()
        self.puzzle.pathPointResampler.resample_points.assert_not_called()

    def test_non_black_shape_does_not_move_player_or_clear_surface(self):
        self.puzzle.drawing.color = (255, 0, 0)

        self.puzzle.moveObject(self.shape)

        self.puzzle.physicsObject.follow_along_path.assert_not_called()
        self.puzzle.drawingSurface.clear.assert_not_called()

    def test_black_shape_without_points_is_ignored(self):
        self.shape.points = ()

        self.puzzle.moveObject(self.shape)

        self.puzzle.physicsObject.follow_along_path.assert_not_called()
        self.puzzle.drawingSurface.clear.assert_not_called()


class TestPuzzleRestartTests(unittest.TestCase):
    def make_puzzle(self, is_won=False, is_lost=False):
        puzzle = TestPuzzle.__new__(TestPuzzle)
        puzzle.SCREEN = pygame.Surface((100, 100))
        puzzle.NAME = "testPuzzle"
        puzzle.game = SimpleNamespace(is_won=is_won, is_lost=is_lost)
        puzzle.UI = SimpleNamespace(
            restart_button_rect=pygame.Rect(20, 20, 60, 30)
        )
        puzzle.drawing = SimpleNamespace(
            color=(0, 0, 0),
            drawUpdate=Mock(),
        )
        puzzle.screenElementManager = SimpleNamespace(update=Mock())
        return puzzle

    def test_r_key_restarts_the_current_level(self):
        puzzle = self.make_puzzle()
        key_event = pygame.event.Event(
            pygame.KEYDOWN,
            key=pygame.K_r,
        )

        with (
            patch("elements.scenes.testPuzzle.pygame.event.get", return_value=[key_event]),
            patch.object(EventManager, "changeScene") as change_scene,
        ):
            puzzle.update()

        change_scene.assert_called_once_with(puzzle, "testPuzzle")

    def test_restart_button_restarts_after_game_conclusion(self):
        puzzle = self.make_puzzle(is_lost=True)
        click_event = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1,
            pos=(30, 30),
        )

        with (
            patch("elements.scenes.testPuzzle.pygame.event.get", return_value=[click_event]),
            patch.object(EventManager, "changeScene") as change_scene,
        ):
            puzzle.update()

        change_scene.assert_called_once_with(puzzle, "testPuzzle")
        puzzle.drawing.drawUpdate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
