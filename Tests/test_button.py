import unittest
from unittest.mock import Mock, patch

import pygame

from elements.UI.button import ImageButton


class ImageButtonHoverTests(unittest.TestCase):
    def test_hover_callback_runs_when_pointer_is_over_button(self):
        screen = pygame.Surface((100, 100))
        image = pygame.Surface((20, 10))
        button = ImageButton(10, 10, image, screen)
        callback = Mock()
        button.is_hovering_callback = callback

        with patch("pygame.mouse.get_pos", return_value=(15, 15)):
            self.assertTrue(button.is_hovering())

        callback.assert_called_once_with()

    def test_hover_callback_does_not_run_when_pointer_is_outside_button(self):
        screen = pygame.Surface((100, 100))
        image = pygame.Surface((20, 10))
        button = ImageButton(10, 10, image, screen)
        callback = Mock()
        button.is_hovering_callback = callback

        with patch("pygame.mouse.get_pos", return_value=(50, 50)):
            self.assertFalse(button.is_hovering())

        callback.assert_not_called()


if __name__ == "__main__":
    unittest.main()
