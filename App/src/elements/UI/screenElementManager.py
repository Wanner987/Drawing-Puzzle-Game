from typing import Any, Literal

import pygame

from ..button import Button, ImageButton
from ..scenes.scene import Scene

ButtonType = Literal["Color", "ImageButton"]


class ScreenElementManager:
    def __init__(
        self,
        screen: pygame.Surface,
        button_elements: dict[str, dict[str, Any]],
    ):
        self.screen = screen
        self.button_elements = button_elements
        self.buttons: dict[str, Button] = {}

    def enter(self):
        self.buttons = {}
        screen_width, screen_height = self.screen.get_size()

        for name, element in self.button_elements.items():
            button_type: ButtonType = element["ButtonType"]
            position = element["position"]
            if button_type == "Color":
                width, height = element["size"]
                x = int(screen_width * position[0] / 100 - width / 2)
                y = int(screen_height * position[1] / 100 - height / 2)
                button = Button(
                    x,
                    y,
                    width,
                    height,
                    element["color"],
                    self.screen,
                )
            elif button_type == "ImageButton":
                has_image = "image" in element
                has_surface = "surface" in element
                if has_image == has_surface:
                    raise ValueError(
                        f"Image button '{name}' must define exactly one of "
                        "'image' or 'surface'"
                    )

                if has_image:
                    image = pygame.image.load(element["image"]).convert_alpha()
                else:
                    image = element["surface"]

                scale = element["scale"]
                x = int(
                    screen_width * position[0] / 100
                    - image.get_width() * scale / 2
                )
                y = int(
                    screen_height * position[1] / 100
                    - image.get_height() * scale / 2
                )
                button = ImageButton(x, y, image, self.screen, scale)
            else:
                raise ValueError(f"Unsupported ButtonType: {button_type!r}")

            if element["can click"] and "hovering" in element:
                hover_callback = element["hovering"]
                button.is_hovering_callback = (
                    lambda button=button, callback=hover_callback: callback(button)
                )
            self.buttons[name] = button

        for button in self.buttons.values():
            button.display()

    def update(self, scene: Scene):
        for button in self.buttons.values():
            button.display()

        for name, element in self.button_elements.items():
            if element["can click"] and self.buttons[name].is_clicked():
                element["clicked"](scene)