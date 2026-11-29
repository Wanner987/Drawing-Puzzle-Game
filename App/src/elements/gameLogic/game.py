from ..eventManager import EventManager
from .physics.physicsObject import PhysicsObject
from .layout import Layout
from .physics.collisionManager import collisionManager
from .wall import Wall
from .wallPoint import WallPoint
from ..drawing.regocnizableShapes import Color, RecognizedShape

POSSIBLE_COLORS = (
    "RED",
    "BLUE",
    "YELLOW",
    "PURPLE",
    "ORANGE",
    "GREEN",
    "BLACK",
)

class Game:
    def __init__(
        self,
        playerObject: PhysicsObject,
        layout: Layout
    ):
        self.player = playerObject
        self.layout = layout
        self.goal = layout.goal
        self.collision_manager = collisionManager()

        self.player.set_position(layout.player.position)
        self.player.set_color(layout.player.color)

        self.physics_objects = [playerObject]
        self.collisions: list[tuple[Wall, list[WallPoint]]] = []
        self.drawnShapes : list[RecognizedShape] = []
        self.currentDrawingColor: Color = (0, 0, 0)
        EventManager.onShapeRecognized.append(self.add_recognized_shape)

        self.is_running = True
        self.is_won = False
        self.is_lost = False

    def update(self, delta_time: float, currentDrawingColor: Color):
        """Coordinates a complete gameplay update."""
        self.currentDrawingColor = currentDrawingColor
        if self.is_lost or self.is_won:
            return
        
        self.physics_update(delta_time)
        self.check_game_state()

    def physics_update(self, delta_time: float):
        """Updates physics objects and checks for wall collisions."""
        for obj in self.physics_objects:
            obj.update(delta_time)

        self.check_collisions()

    def check_collisions(self) -> list[tuple[Wall, list[WallPoint]]] | None:
        """Checks collisions between relevant objects."""
        self.collisions = [
            collision
            for wall in self.layout.walls
            if (collision := self.collision_manager.check_collision(self.player, wall))
            is not None
        ]
        return self.collisions

    def check_game_state(self):
        """Checks win/loss conditions."""
        if self.goal.is_colliding_with(self.player):
            self.goal.is_goal_reached = True
            self.is_won = True

        collisions = self.check_collisions()
        if collisions:
            collisions = collisions[0]
            collisionWall : Wall = collisions[0]
            collisionPoints : list[WallPoint] = collisions[1]
            if collisionWall.color == "RED":
                self.is_lost = True

    def add_recognized_shape(self, shape : RecognizedShape):
        shape.color = self.currentDrawingColor
        self.drawnShapes.append(shape)

    def set_drawing_color(self, color: Color):
        self.currentDrawingColor = color

