import math
import unittest

import pygame

from elements.gameLogic.physics.physicsObject import PhysicsObject


class PhysicsObjectTests(unittest.TestCase):
    def test_bounce_reflects_velocity_against_normal(self):
        physics_object = PhysicsObject((0, 0), velocity=(3, 4))

        physics_object.bounce(pygame.Vector2(0, -5))

        self.assertEqual(physics_object.velocity, pygame.Vector2(3, -4))

    def test_bounce_leaves_velocity_unchanged_when_moving_away(self):
        physics_object = PhysicsObject((0, 0), velocity=(3, 4))
        initial_velocity = physics_object.velocity.copy()

        physics_object.bounce(pygame.Vector2(0, 1))

        self.assertEqual(physics_object.velocity, initial_velocity)

    def test_bounce_rejects_zero_normal(self):
        physics_object = PhysicsObject((0, 0), velocity=(3, 4))

        with self.assertRaises(ValueError):
            physics_object.bounce(pygame.Vector2())

    def test_boost_multiplies_velocity(self):
        physics_object = PhysicsObject((0, 0), velocity=(3, 4))

        physics_object.boost(2)

        self.assertEqual(physics_object.velocity, pygame.Vector2(6, 8))

    def test_set_position_preserves_vector2_for_physics_updates(self):
        physics_object = PhysicsObject((0, 0), velocity=(1, 0))

        physics_object.set_position((5, 7))
        physics_object.update(0.5)

        self.assertEqual(physics_object.position, pygame.Vector2(5.5, 7))

    def test_air_resistance_damps_velocity_over_time(self):
        physics_object = PhysicsObject(
            (0, 0),
            velocity=(10, 0),
            air_resistance=1,
        )

        physics_object.update(1)

        expected_velocity = 10 * math.exp(-1)
        self.assertAlmostEqual(physics_object.velocity.x, expected_velocity)
        self.assertAlmostEqual(physics_object.position.x, expected_velocity)

    def test_air_resistance_rejects_negative_or_non_finite_values(self):
        physics_object = PhysicsObject((0, 0))

        for coefficient in (-1, float("inf"), float("nan")):
            with self.subTest(coefficient=coefficient):
                with self.assertRaises(ValueError):
                    physics_object.set_air_resistance(coefficient)

    def test_boost_rejects_negative_or_non_finite_factors(self):
        physics_object = PhysicsObject((0, 0), velocity=(3, 4))

        for factor in (-1, float("inf"), float("nan")):
            with self.subTest(factor=factor):
                with self.assertRaises(ValueError):
                    physics_object.boost(factor)

    def test_add_gravity_adds_downward_acceleration_independent_of_mass(self):
        physics_object = PhysicsObject((0, 0), mass=5)

        physics_object.add_gravity(9.8)

        self.assertEqual(physics_object.acceleration, pygame.Vector2(0, 9.8))

    def test_gravity_affects_velocity_and_position_during_update(self):
        physics_object = PhysicsObject((0, 0))
        physics_object.add_gravity(10)

        physics_object.update(0.5)

        self.assertEqual(physics_object.velocity, pygame.Vector2(0, 5))
        self.assertEqual(physics_object.position, pygame.Vector2(0, 2.5))
        self.assertEqual(physics_object.acceleration, pygame.Vector2())

    def test_gravity_well_attracts_object_each_update(self):
        physics_object = PhysicsObject((0, 0))
        physics_object.add_gravity_well(
            (10, 0),
            acceleration=2,
            duration_updates=2,
        )

        physics_object.update(1)
        physics_object.update(1)
        physics_object.update(1)

        self.assertEqual(physics_object.velocity, pygame.Vector2(4, 0))
        self.assertEqual(physics_object.position, pygame.Vector2(10, 0))
        self.assertEqual(physics_object._gravity_wells, [])

    def test_gravity_well_rejects_invalid_values(self):
        physics_object = PhysicsObject((0, 0))

        for center, acceleration, duration_updates in (
            ((float("inf"), 0), 1, 1),
            ((0, 0), -1, 1),
            ((0, 0), float("nan"), 1),
            ((0, 0), 1, 0),
            ((0, 0), 1, 1.5),
        ):
            with self.subTest(
                center=center,
                acceleration=acceleration,
                duration_updates=duration_updates,
            ):
                with self.assertRaises(ValueError):
                    physics_object.add_gravity_well(
                        center,
                        acceleration=acceleration,
                        duration_updates=duration_updates,
                    )

    def test_add_gravity_rejects_non_finite_values(self):
        physics_object = PhysicsObject((0, 0))

        for gravity in (float("inf"), float("nan")):
            with self.subTest(gravity=gravity):
                with self.assertRaises(ValueError):
                    physics_object.add_gravity(gravity)

    def test_follow_along_path_holds_segment_direction_for_configured_updates(self):
        physics_object = PhysicsObject((0, 0))
        physics_object.follow_along_path(
            [(0, 0), (100, 0), (100, 100)],
            acceleration=2,
            updates_per_point=2,
        )

        physics_object.update(1)
        self.assertEqual(physics_object.velocity, pygame.Vector2(2, 0))

        physics_object.update(1)
        self.assertEqual(physics_object.velocity, pygame.Vector2(4, 0))
        self.assertEqual(physics_object._path_index, 1)

        physics_object.update(1)
        self.assertEqual(physics_object.velocity, pygame.Vector2(4, 4))

    def test_follow_along_path_multiplies_acceleration_when_direction_changes(self):
        physics_object = PhysicsObject((0, 0))
        physics_object.follow_along_path(
            [(0, 0), (100, 0), (100, 100)],
            acceleration=2,
            updates_per_point=1,
            direction_change_multiplier=3,
        )

        physics_object.update(1)
        physics_object.update(1)

        self.assertEqual(physics_object.velocity, pygame.Vector2(2, 6))

    def test_follow_along_path_does_not_multiply_acceleration_on_straight_path(self):
        physics_object = PhysicsObject((0, 0))
        physics_object.follow_along_path(
            [(0, 0), (100, 0), (200, 0)],
            acceleration=2,
            updates_per_point=1,
            direction_change_multiplier=3,
        )

        physics_object.update(1)
        physics_object.update(1)

        self.assertEqual(physics_object.velocity, pygame.Vector2(4, 0))

    def test_follow_along_path_advances_waypoints_without_mutating_input(self):
        physics_object = PhysicsObject((0, 0))
        path = [(0, 0), (100, 0), (100, 100)]
        physics_object.follow_along_path(
            path,
            acceleration=2,
            updates_per_point=1,
            direction_change_multiplier=1,
        )

        physics_object.update(1)
        physics_object.update(1)

        self.assertEqual(physics_object.velocity.y, 2)
        self.assertEqual(path, [(0, 0), (100, 0), (100, 100)])

    def test_follow_along_path_keeps_velocity_after_the_final_waypoint(self):
        physics_object = PhysicsObject((0, 0), velocity=(4, 0))
        physics_object.follow_along_path(
            [(0, 0), (2, 0)],
            acceleration=0,
            updates_per_point=1,
        )

        physics_object.update(1)

        self.assertEqual(physics_object.position, pygame.Vector2(4, 0))
        self.assertEqual(physics_object.velocity, pygame.Vector2(4, 0))
        self.assertEqual(physics_object._path, [])

        physics_object.update(1)

        self.assertEqual(physics_object.position, pygame.Vector2(8, 0))
        self.assertEqual(physics_object.velocity, pygame.Vector2(4, 0))

    def test_follow_along_path_rejects_invalid_acceleration(self):
        physics_object = PhysicsObject((0, 0))

        for acceleration in (-1, float("inf"), float("nan")):
            with self.subTest(acceleration=acceleration):
                with self.assertRaises(ValueError):
                    physics_object.follow_along_path(
                        [(10, 0)],
                        acceleration=acceleration,
                    )

    def test_follow_along_path_rejects_invalid_update_count(self):
        physics_object = PhysicsObject((0, 0))

        for updates_per_point in (0, -1, 1.5):
            with self.subTest(updates_per_point=updates_per_point):
                with self.assertRaises(ValueError):
                    physics_object.follow_along_path(
                        [(0, 0), (10, 0)],
                        updates_per_point=updates_per_point,
                    )

    def test_follow_along_path_rejects_invalid_direction_change_multiplier(self):
        physics_object = PhysicsObject((0, 0))

        for multiplier in (-1, float("inf"), float("nan")):
            with self.subTest(multiplier=multiplier):
                with self.assertRaises(ValueError):
                    physics_object.follow_along_path(
                        [(0, 0), (10, 0)],
                        direction_change_multiplier=multiplier,
                    )


if __name__ == "__main__":
    unittest.main()
