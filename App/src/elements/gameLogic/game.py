import math

import pygame

from ..eventManager import EventManager
from .physics.physicsObject import PhysicsObject
from .layout import Layout
from .physics.collisionManager import collisionManager
from .wall import Wall
from .wallPoint import WallPoint
from ..drawing.regocnizableShapes import (
    MAX_SHAPE_TRANSPARENCY,
    Color,
    RecognizedShape,
)

BLACK_COLOR = (0, 0, 0)
BLUE_COLOR = (0, 0, 255)
GREEN_COLOR = tuple(pygame.Color("GREEN")[:3])
PURPLE_COLOR = tuple(pygame.Color("PURPLE")[:3])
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
        layout: Layout,
        world_size: tuple[int, int],
        green_shape_acceleration: float,
        purple_shape_gravity: float,
        drawn_shape_stroke_width: float,
    ):
        if world_size[0] <= 0 or world_size[1] <= 0:
            raise ValueError("world_size dimensions must be positive")
        if (
            not math.isfinite(green_shape_acceleration)
            or green_shape_acceleration < 0
        ):
            raise ValueError(
                "green_shape_acceleration must be finite and non-negative"
            )
        if not math.isfinite(purple_shape_gravity) or purple_shape_gravity < 0:
            raise ValueError(
                "purple_shape_gravity must be finite and non-negative"
            )
        if not math.isfinite(drawn_shape_stroke_width) or drawn_shape_stroke_width < 1:
            raise ValueError("drawn_shape_stroke_width must be at least 1")

        self.player = playerObject
        self.layout = layout
        self.world_size = world_size
        self.green_shape_acceleration = green_shape_acceleration
        self.purple_shape_gravity = purple_shape_gravity
        self.drawn_shape_stroke_width = drawn_shape_stroke_width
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
            self._apply_drawn_shape_effects(obj)
            obj.update(delta_time)
            self._bounce_off_blue_wall_points(obj)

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
        if self._player_is_out_of_bounds():
            self.is_lost = True
            return

        if self.goal.is_colliding_with(self.player):
            self.goal.is_goal_reached = True
            self.is_won = True

        collisions = self.check_collisions()
        if collisions:
            collisions = collisions[0]
            collisionWall : Wall = collisions[0]
            collisionPoints : list[WallPoint] = collisions[1]
            for point in collisionPoints:
                if point.color == "RED":
                    self.is_lost = True

    def _player_is_out_of_bounds(self) -> bool:
        x, y = self.player.position
        radius = self.player.radius
        width, height = self.world_size
        return (
            x - radius < 0
            or y - radius < 0
            or x + radius > width
            or y + radius > height
        )

    def _apply_drawn_shape_effects(self, physics_object: PhysicsObject):
        effect_color = None
        for shape in self.drawnShapes:
            if shape.transparency >= MAX_SHAPE_TRANSPARENCY:
                continue

            tangent = self._shape_tangent_if_overlapping(
                physics_object,
                shape,
            )
            if tangent is None:
                continue

            if shape.color == GREEN_COLOR:
                physics_object.add_acceleration(
                    tangent * self.green_shape_acceleration
                )
                effect_color = GREEN_COLOR
            elif shape.color == PURPLE_COLOR:
                physics_object.set_gravity_acceleration(
                    self.purple_shape_gravity
                )
                physics_object.set_color(PURPLE_COLOR)
                effect_color = PURPLE_COLOR

        physics_object.set_effect_color(effect_color)

    def _shape_tangent_if_overlapping(
        self,
        physics_object: PhysicsObject,
        shape: RecognizedShape,
    ) -> pygame.Vector2 | None:
        points = [pygame.Vector2(point) for point in shape.points]
        if len(points) < 2:
            return None

        max_distance = (
            physics_object.radius + self.drawn_shape_stroke_width / 2
        )
        position = physics_object.position
        if shape.kind == "circle":
            if shape.radius is None or shape.radius <= 0:
                return None
            distance_from_center = position.distance_to(
                pygame.Vector2(shape.center)
            )
            if abs(distance_from_center - shape.radius) > max_distance:
                return None
            return self._nearest_segment_tangent(position, points, True)

        return self._nearest_segment_tangent(
            position,
            points,
            False,
            max_distance,
        )

    @staticmethod
    def _nearest_segment_tangent(
        position: pygame.Vector2,
        points: list[pygame.Vector2],
        close_path: bool,
        max_distance: float | None = None,
    ) -> pygame.Vector2 | None:
        segments = list(zip(points, points[1:]))
        if close_path:
            segments.append((points[-1], points[0]))

        nearest_distance_squared = math.inf
        nearest_tangent = None
        for start, end in segments:
            segment = end - start
            if segment.length_squared() == 0:
                continue

            projection = max(
                0,
                min(
                    1,
                    (position - start).dot(segment)
                    / segment.length_squared(),
                ),
            )
            closest_point = start + segment * projection
            distance_squared = (position - closest_point).length_squared()
            if distance_squared < nearest_distance_squared:
                nearest_distance_squared = distance_squared
                nearest_tangent = segment.normalize()

        if (
            max_distance is not None
            and nearest_distance_squared > max_distance**2
        ):
            return None
        return nearest_tangent

    def _bounce_off_blue_wall_points(self, physics_object: PhysicsObject):
        blue_points = []
        for wall in self.layout.walls:
            collision = self.collision_manager.check_collision(
                physics_object,
                wall,
            )
            if collision is None:
                continue
            blue_points.extend(
                point
                for point in collision[1]
                if point.color in ("BLUE", BLUE_COLOR)
            )

        if not blue_points:
            return

        point = min(
            blue_points,
            key=lambda wall_point: (
                (physics_object.position.x - wall_point.position[0]) ** 2
                + (physics_object.position.y - wall_point.position[1]) ** 2
            ),
        )
        normal = (
            physics_object.position.x - point.position[0],
            physics_object.position.y - point.position[1],
        )
        if normal == (0, 0):
            normal = (
                -physics_object.velocity.x,
                -physics_object.velocity.y,
            )
        if normal != (0, 0):
            if physics_object.bounce(normal):
                physics_object.clear_path()

    def add_recognized_shape(self, shape : RecognizedShape):
        shape.color = self.currentDrawingColor
        if shape.kind == "circle":
            if shape.radius is None or shape.radius <= 0:
                raise ValueError("A recognized circle must have a positive radius")

            if self.currentDrawingColor != BLACK_COLOR:
                radius_squared = shape.radius**2
                center_x, center_y = shape.center
                for wall in self.layout.walls:
                    for wall_point in wall.wallPoints:
                        dx = wall_point.position[0] - center_x
                        dy = wall_point.position[1] - center_y
                        if dx * dx + dy * dy <= radius_squared:
                            wall_point.color = self.currentDrawingColor

        self.drawnShapes.append(shape)

    def set_drawing_color(self, color: Color):
        self.currentDrawingColor = color

