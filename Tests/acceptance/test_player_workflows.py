import unittest
from types import SimpleNamespace
from unittest.mock import Mock

import pygame

from elements.drawing.recognizeDrawing import recognizeDrawing
from elements.gameLogic.game import Game
from elements.gameLogic.layout import Layout
from elements.gameLogic.physics.physicsObject import PhysicsObject
from elements.scenes.testPuzzle import TestPuzzle
from elements.UI.gameUI import gameUI


class PlayerWorkflowAcceptanceTests(unittest.TestCase):
    def setUp(self):
        pygame.display.init()
        pygame.font.init()

    def tearDown(self):
        pygame.display.quit()

    def test_player_can_draw_and_select_a_recognized_line(self):
        recognizer = recognizeDrawing()
        shape = recognizer.recognize([(100, 100), (150, 100), (200, 100)])

        self.assertIsNotNone(shape)
        self.assertEqual(shape.kind, "line")
        self.assertAlmostEqual(shape.direction, 0)

    def test_player_can_change_drawing_color_and_apply_it_to_a_shape(self):
        puzzle = TestPuzzle.__new__(TestPuzzle)
        puzzle.drawing = SimpleNamespace(color=(0, 0, 0))
        puzzle.game = SimpleNamespace(set_drawing_color=Mock())

        puzzle.set_drawing_color("BLUE")

        self.assertEqual(puzzle.drawing.color, (0, 0, 255))
        puzzle.game.set_drawing_color.assert_called_once_with((0, 0, 255))

    def test_player_sees_win_result_when_goal_is_reached(self):
        layout = Layout("testLayout.json")
        player = PhysicsObject(layout.goal.position)
        game = Game(
            player,
            layout,
            world_size=(1000, 700),
            green_shape_acceleration=50,
            purple_shape_gravity=50,
            drawn_shape_stroke_width=5,
        )
        player.set_position(layout.goal.position)

        game.check_game_state()
        ui = gameUI(game, pygame.Surface((300, 300)))
        ui.game_conclusion()

        self.assertTrue(game.is_won)
        self.assertIsNotNone(ui.restart_button_rect)

    def test_player_sees_loss_result_at_red_wall(self):
        layout = Layout("testLayout.json")
        red_wall = next(wall for wall in layout.walls if wall.color == "RED")
        point = red_wall.wallPoints[0]
        player = PhysicsObject(point.position)
        game = Game(
            player,
            layout,
            world_size=(1000, 700),
            green_shape_acceleration=50,
            purple_shape_gravity=50,
            drawn_shape_stroke_width=5,
        )
        player.set_position(point.position)

        game.check_game_state()
        ui = gameUI(game, pygame.Surface((300, 300)))
        ui.game_conclusion()

        self.assertTrue(game.is_lost)
        self.assertIsNotNone(ui.restart_button_rect)

    def test_puzzle_restart_controls_are_available_after_conclusion(self):
        game = SimpleNamespace(is_won=True, is_lost=False)
        ui = gameUI(game, pygame.Surface((300, 300)))

        ui.game_conclusion()

        restart = ui.restart_button_rect
        self.assertIsNotNone(restart)
        self.assertGreater(restart.bottom, 150)
        self.assertGreater(restart.width, 0)


if __name__ == "__main__":
    unittest.main()
