import json
from pathlib import Path

from .playerObject import playerObject
from .wall import Wall
from .goal import Goal

POSSIBLE_COLORS = (
    "RED",
    "BLUE",
    "YELLOW",
    "PURPLE",
    "ORANGE",
    "GREEN",
    "BLACK",
)

class Layout:
    def __init__(self, layout_name: str | Path = "testLayout.json"):
        layouts_folder = Path(__file__).resolve().parent.parent / "layouts"
        layout_path = Path(layout_name)
        if not layout_path.is_absolute():
            layout_path = layouts_folder / layout_path

        with layout_path.open(encoding="utf-8") as layout_file:
            data = json.load(layout_file)

        player_data = data["player"]
        player_color = self._validate_color(
            player_data["start color"], "player"
        )
        self.player = playerObject(
            tuple(player_data["start position"]), player_color
        )

        self.walls: list[Wall] = []
        for wall_data in data["walls"]:
            wall_color = self._validate_color(wall_data["color"], "wall")
            points = tuple(tuple(point) for point in wall_data["points"])
            self.walls.append(Wall(points, wall_color))

        self.goal = Goal(tuple(data["goal"]["position"]))

    @staticmethod
    def _validate_color(color: str, object_type: str) -> str:
        if color not in POSSIBLE_COLORS:
            raise ValueError(
                f"Invalid {object_type} color {color!r}; "
                f"expected one of {POSSIBLE_COLORS}."
            )
        return color