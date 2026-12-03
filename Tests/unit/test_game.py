import unittest
from types import SimpleNamespace

import pygame

from elements.drawing.regocnizableShapes import RecognizedShape
from elements.gameLogic.game import Game
from elements.gameLogic.physics.collisionManager import collisionManager
from elements.gameLogic.physics.physicsObject import PhysicsObject
from elements.gameLogic.wallPoint import WallPoint


class GameBoundsTests(unittest.TestCase):
    def make_game(self, player_position, player_radius=5):
        game = Game.__new__(Game)
        game.player = PhysicsObject(player_position)
        game.player.radius = player_radius
        game.world_size = (100, 80)
        game.goal = SimpleNamespace(
            is_colliding_with=lambda player: False,
            is_goal_reached=False,
        )
        game.layout = SimpleNamespace(walls=[])
        game.is_lost = False
        game.is_won = False
        return game

    def test_player_loses_when_its_body_crosses_world_bounds(self):
        for position in ((4, 40), (96, 40), (50, 4), (50, 76)):
            with self.subTest(position=position):
                game = self.make_game(position)

                game.check_game_state()

                self.assertTrue(game.is_lost)
                self.assertFalse(game.is_won)

    def test_player_remains_in_bounds_when_its_edge_touches_world_bounds(self):
        game = self.make_game((5, 40))

        game.check_game_state()

        self.assertFalse(game.is_lost)


class GameShapeInteractionTests(unittest.TestCase):
    def make_game(
        self,
        physics_objects,
        walls=None,
        shapes=None,
        green_shape_acceleration=50,
        purple_shape_gravity=50,
        drawn_shape_stroke_width=5,
    ):
        game = Game.__new__(Game)
        game.player = physics_objects[0]
        game.physics_objects = physics_objects
        game.layout = SimpleNamespace(walls=walls or [])
        game.collision_manager = collisionManager()
        game.drawnShapes = shapes or []
        game.collisions = []
        game.green_shape_acceleration = green_shape_acceleration
        game.purple_shape_gravity = purple_shape_gravity
        game.drawn_shape_stroke_width = drawn_shape_stroke_width
        return game

    def test_black_circle_does_not_recolor_wall_points(self):
        wall_point = WallPoint((10, 10), "RED", 5)
        game = Game.__new__(Game)
        game.currentDrawingColor = (0, 0, 0)
        game.drawnShapes = []
        game.layout = SimpleNamespace(
            walls=[SimpleNamespace(wallPoints=[wall_point])]
        )
        circle = RecognizedShape(
            kind="circle",
            points=(),
            center=(10, 10),
            bounds=(0, 0, 20, 20),
            radius=10,
        )

        game.add_recognized_shape(circle)

        self.assertEqual(wall_point.color, "RED")
        self.assertEqual(game.drawnShapes, [circle])

    def test_green_shape_accelerates_along_the_local_stroke_direction(self):
        physics_object = PhysicsObject((10, 5))
        shape = RecognizedShape(
            kind="line",
            points=((0, 0), (20, 0)),
            center=(10, 0),
            bounds=(0, 0, 20, 0),
            color=tuple(pygame.Color("GREEN")[:3]),
        )
        game = self.make_game(
            [physics_object],
            shapes=[shape],
            green_shape_acceleration=25,
        )

        game.physics_update(0.1)

        self.assertAlmostEqual(physics_object.velocity.x, 2.5)
        self.assertEqual(physics_object.velocity.y, 0)

    def test_green_effect_color_is_temporary_and_preserves_base_color(self):
        physics_object = PhysicsObject((10, 5))
        physics_object.set_color("red")
        shape = RecognizedShape(
            kind="line",
            points=((0, 0), (20, 0)),
            center=(10, 0),
            bounds=(0, 0, 20, 0),
            color=tuple(pygame.Color("GREEN")[:3]),
        )
        game = self.make_game([physics_object], shapes=[shape])
        surface = pygame.Surface((100, 100))

        game.physics_update(0)
        physics_object.draw(surface)

        green = tuple(pygame.Color("GREEN")[:3])
        self.assertEqual(physics_object.effect_color, green)
        self.assertEqual(physics_object.color, "red")
        self.assertEqual(surface.get_at((10, 5))[:3], green)

        physics_object.position.update(50, 50)
        game.physics_update(0)
        physics_object.draw(surface)

        self.assertIsNone(physics_object.effect_color)
        self.assertEqual(physics_object.color, "red")
        self.assertEqual(surface.get_at((50, 50))[:3], (255, 0, 0))

    def test_purple_shape_applies_downward_gravity_while_overlapping(self):
        physics_object = PhysicsObject((10, 5))
        shape = RecognizedShape(
            kind="line",
            points=((0, 0), (20, 0)),
            center=(10, 0),
            bounds=(0, 0, 20, 0),
            color=tuple(pygame.Color("PURPLE")[:3]),
        )
        game = self.make_game(
            [physics_object],
            shapes=[shape],
            purple_shape_gravity=20,
        )

        game.physics_update(0.1)

        self.assertEqual(physics_object.velocity.x, 0)
        self.assertAlmostEqual(physics_object.velocity.y, 2)

    def test_purple_gravity_continues_as_constant_acceleration_after_contact(self):
        physics_object = PhysicsObject((10, 5))
        shape = RecognizedShape(
            kind="line",
            points=((0, 0), (20, 0)),
            center=(10, 0),
            bounds=(0, 0, 20, 0),
            color=tuple(pygame.Color("PURPLE")[:3]),
        )
        game = self.make_game(
            [physics_object],
            shapes=[shape],
            purple_shape_gravity=20,
        )

        game.physics_update(0.1)
        physics_object.position.update(50, 50)
        game.physics_update(0.1)

        self.assertAlmostEqual(physics_object.velocity.y, 4)

    def test_purple_contact_permanently_changes_object_color(self):
        physics_object = PhysicsObject((10, 5))
        physics_object.set_color("red")
        shape = RecognizedShape(
            kind="line",
            points=((0, 0), (20, 0)),
            center=(10, 0),
            bounds=(0, 0, 20, 0),
            color=tuple(pygame.Color("PURPLE")[:3]),
        )
        game = self.make_game([physics_object], shapes=[shape])
        surface = pygame.Surface((100, 100))

        game.physics_update(0)
        physics_object.draw(surface)

        purple = tuple(pygame.Color("PURPLE")[:3])
        self.assertEqual(physics_object.effect_color, purple)
        self.assertEqual(physics_object.color, purple)
        self.assertEqual(surface.get_at((10, 5))[:3], purple)

        physics_object.position.update(50, 50)
        game.physics_update(0)
        physics_object.draw(surface)

        self.assertIsNone(physics_object.effect_color)
        self.assertEqual(physics_object.color, purple)
        self.assertEqual(surface.get_at((50, 50))[:3], purple)

    def test_blue_wall_point_bounces_physics_object(self):
        physics_object = PhysicsObject((5, 0), velocity=(-10, 0))
        physics_object.radius = 5
        wall_point = WallPoint((0, 0), (0, 0, 255), 5)
        wall = SimpleNamespace(wallPoints=[wall_point])
        game = self.make_game([physics_object], walls=[wall])

        game.physics_update(0)

        self.assertEqual(physics_object.velocity, pygame.Vector2(10, 0))

    def test_blue_wall_bounce_clears_active_follow_path(self):
        physics_object = PhysicsObject((5, 0), velocity=(-10, 0))
        physics_object.radius = 5
        physics_object.follow_along_path(
            [(5, 0), (20, 0), (30, 0)],
            acceleration=10,
        )
        wall_point = WallPoint((0, 0), (0, 0, 255), 5)
        wall = SimpleNamespace(wallPoints=[wall_point])
        game = self.make_game([physics_object], walls=[wall])

        game.physics_update(0)

        self.assertEqual(physics_object.velocity, pygame.Vector2(10, 0))
        self.assertEqual(physics_object._path, [])

    def test_recolored_blue_wall_point_bounces_physics_object(self):
        physics_object = PhysicsObject((5, 0), velocity=(-10, 0))
        physics_object.radius = 5
        wall_point = WallPoint((0, 0), "RED", 5)
        wall = SimpleNamespace(wallPoints=[wall_point])
        game = self.make_game([physics_object], walls=[wall])
        game.currentDrawingColor = tuple(pygame.Color("BLUE")[:3])
        blue_circle = RecognizedShape(
            kind="circle",
            points=(),
            center=(0, 0),
            bounds=(-5, -5, 10, 10),
            radius=5,
        )

        game.add_recognized_shape(blue_circle)
        game.physics_update(0)

        self.assertEqual(wall_point.color, tuple(pygame.Color("BLUE")[:3]))
        self.assertEqual(physics_object.velocity, pygame.Vector2(10, 0))

    def test_faded_shapes_no_longer_apply_physics_effects(self):
        physics_object = PhysicsObject((10, 5))
        shape = RecognizedShape(
            kind="line",
            points=((0, 0), (20, 0)),
            center=(10, 0),
            bounds=(0, 0, 20, 0),
            color=(0, 128, 0),
            transparency=255,
        )
        game = self.make_game([physics_object], shapes=[shape])

        game.physics_update(0.1)

        self.assertEqual(physics_object.velocity, pygame.Vector2())


if __name__ == "__main__":
    unittest.main()
