import unittest
from unittest.mock import Mock, patch

import pygame

from elements.UI.button import Button, ImageButton
from elements.UI.screenElementManager import ScreenElementManager
from elements.sceneManager import SceneManager
from elements.scenes.scene import Scene


class ButtonAndElementManagerTests(unittest.TestCase):
    def setUp(self):
        pygame.display.init()
        pygame.font.init()

    def tearDown(self):
        pygame.display.quit()

    def test_button_display_and_click_boundaries(self):
        screen = pygame.Surface((100, 100))
        button = Button(10, 10, 20, 20, "red", screen)

        button.display()
        with patch("pygame.mouse.get_pos", return_value=(10, 10)):
            with patch("pygame.mouse.get_pressed", return_value=(1, 0, 0)):
                self.assertTrue(button.is_clicked())

        with patch("pygame.mouse.get_pos", return_value=(30, 30)):
            self.assertTrue(button.is_hovering())

    def test_image_button_scales_and_displays_image(self):
        screen = pygame.Surface((100, 100))
        image = pygame.Surface((10, 5))
        button = ImageButton(20, 30, image, screen, scale=2)

        button.display()

        self.assertEqual(button.width, 20)
        self.assertEqual(button.height, 10)
        self.assertEqual(button.collisionBox, pygame.Rect(20, 30, 20, 10))

    def test_screen_manager_builds_color_buttons_and_runs_hover_click(self):
        screen = pygame.Surface((200, 100))
        hovered = Mock()
        clicked = Mock()
        elements = {
            "Start": {
                "ButtonType": "Color",
                "position": (50, 50),
                "size": (40, 20),
                "color": "red",
                "can click": True,
                "hovering": hovered,
                "clicked": clicked,
            }
        }
        manager = ScreenElementManager(screen, elements)

        manager.enter()

        self.assertEqual(manager.buttons["Start"].collisionBox, pygame.Rect(80, 40, 40, 20))
        with patch("pygame.mouse.get_pos", return_value=(100, 50)):
            manager.update(Mock())

        hovered.assert_called_once()
        clicked.assert_not_called()

    def test_screen_manager_rejects_unsupported_button_type(self):
        manager = ScreenElementManager(
            pygame.Surface((100, 100)),
            {
                "bad": {
                    "ButtonType": "Unknown",
                    "position": (50, 50),
                    "can click": False,
                }
            },
        )

        with self.assertRaises(ValueError):
            manager.enter()

    def test_screen_manager_requires_exactly_one_image_source(self):
        manager = ScreenElementManager(
            pygame.Surface((100, 100)),
            {
                "bad": {
                    "ButtonType": "ImageButton",
                    "position": (50, 50),
                    "scale": 1,
                    "can click": False,
                }
            },
        )

        with self.assertRaises(ValueError):
            manager.enter()


class SceneManagerTests(unittest.TestCase):
    def setUp(self):
        pygame.display.init()

    def tearDown(self):
        pygame.display.quit()

    def make_manager(self):
        manager = SceneManager.__new__(SceneManager)
        manager.SCREEN = pygame.Surface((100, 100))

        class TestScene(Scene):
            def __init__(self, name):
                super().__init__(manager.SCREEN, name)
                self.enter_count = 0
                self.exit_count = 0

            def enter(self):
                self.enter_count += 1

            def exit(self):
                self.exit_count += 1

            def update(self, delta=0):
                self.delta = delta

        first = TestScene("first")
        second = TestScene("second")
        manager.all_scenes = [first, second]
        manager.SCENES = manager.get_all_scenes()
        manager.CURRENT_SCENE = first
        return manager, first, second

    def test_get_all_scenes_indexes_scenes_by_name(self):
        manager, first, second = self.make_manager()

        self.assertEqual(manager.SCENES, {"first": first, "second": second})

    def test_change_scene_exits_old_and_enters_new_scene(self):
        manager, first, second = self.make_manager()

        manager.change_scene(first, "second")

        self.assertEqual(first.exit_count, 1)
        self.assertEqual(second.enter_count, 1)
        self.assertIs(manager.CURRENT_SCENE, second)

    def test_change_scene_rejects_unknown_scene(self):
        manager, first, _ = self.make_manager()

        with self.assertRaises(KeyError):
            manager.change_scene(first, "missing")

    def test_change_scene_rejects_mismatched_current_scene(self):
        manager, _, second = self.make_manager()
        unrelated = Scene(manager.SCREEN, "unrelated")

        with self.assertRaises(KeyError):
            manager.change_scene(unrelated, "second")

    def test_update_delegates_delta_to_current_scene(self):
        manager, first, _ = self.make_manager()

        manager.update(0.25)

        self.assertEqual(first.delta, 0.25)


if __name__ == "__main__":
    unittest.main()
