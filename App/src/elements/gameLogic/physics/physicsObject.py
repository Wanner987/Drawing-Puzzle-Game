import math
import pygame

class PhysicsObject:
    def __init__(
        self,
        position: tuple[float, float],
        mass: float = 1.0,
        velocity: tuple[float, float] = (0, 0),
        force_multiplyer = 1,
        air_resistance: float = 0.0,
    ):
        # Physical properties
        self.mass = mass
        self.force_multiplyer = force_multiplyer

        # Motion properties
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(velocity)
        self.acceleration = pygame.Vector2(0, 0)
        self.gravity_acceleration = 0.0
        self.air_resistance = 0.0
        self.set_air_resistance(air_resistance)
        self._path: list[pygame.Vector2] = []
        self._path_index = 0
        self._path_acceleration = 0.0
        self._path_direction_change_multiplier = 2.0
        self._path_updates_per_point = 5
        self._path_update_count = 0
        self._gravity_wells: list[tuple[pygame.Vector2, float, int]] = []

        # Rendering properties
        self.radius = 15
        self.color = (255, 0, 0)
        self.effect_color: tuple[int, int, int] | None = None

    def apply_force(self, force: pygame.Vector2):
        """Apply a force to the object using F = ma."""
        self.acceleration += (force / self.mass) * self.force_multiplyer

    def add_acceleration(self, acceleration: pygame.Vector2):
        """Add acceleration directly, independent of the object's mass."""
        acceleration = pygame.Vector2(acceleration)
        if not all(math.isfinite(component) for component in acceleration):
            raise ValueError("Acceleration must contain finite values")

        self.acceleration += acceleration

    def update(self, delta_time: float):
        """Update the object's physics."""
        self._apply_gravity_wells()
        self._accelerate_along_path_segment()
        self.acceleration.y += self.gravity_acceleration

        # Update velocity using acceleration
        self.velocity += self.acceleration * delta_time
        if self.air_resistance:
            self.velocity *= math.exp(-self.air_resistance * delta_time)

        # Update position using velocity
        self.position += self.velocity * delta_time

        # Reset acceleration after each physics update
        self.acceleration.update(0, 0)
        self._advance_path()

    def set_position(self, position: tuple[float, float]):
        self.position.update(position)

    def set_color(self, color: str | tuple[int, int, int]):
        self.color = color

    def set_effect_color(self, color: tuple[int, int, int] | None):
        self.effect_color = color

    def set_air_resistance(self, coefficient: float):
        """Set the velocity drag coefficient in inverse seconds."""
        if not math.isfinite(coefficient) or coefficient < 0:
            raise ValueError(
                "Air resistance must be a finite non-negative value"
            )

        self.air_resistance = coefficient
    
    def draw(self, targetSurface: pygame.Surface):
        """Draw the object."""
        pygame.draw.circle(
            targetSurface,
            self.color if self.effect_color is None else self.effect_color,
            self.position,
            self.radius
        )

    def bounce(self, normal: pygame.Vector2) -> bool:
        """Reflect velocity from a surface normal when moving into it."""
        normal = pygame.Vector2(normal)
        if normal.length_squared() == 0:
            raise ValueError("The collision normal must be non-zero")

        normal.normalize_ip()
        velocity_along_normal = self.velocity.dot(normal)
        if velocity_along_normal < 0:
            self.velocity -= 2 * velocity_along_normal * normal
            return True
        return False

    def boost(self, boostAmount: float):
        """Scale velocity by a non-negative boost factor."""
        if not math.isfinite(boostAmount) or boostAmount < 0:
            raise ValueError("boostAmount must be a finite non-negative value")

        self.velocity *= boostAmount

    def add_gravity(self, gravity : float):
        """Add downward acceleration in screen-coordinate units per second squared."""
        if not math.isfinite(gravity):
            raise ValueError("gravity must be finite")

        self.acceleration.y += gravity

    def set_gravity_acceleration(self, acceleration: float):
        """Set a persistent downward acceleration in screen coordinates."""
        if not math.isfinite(acceleration):
            raise ValueError("acceleration must be finite")

        self.gravity_acceleration = acceleration

    def add_gravity_well(
        self,
        center: tuple[float, float],
        acceleration: float = 50,
        duration_updates: int = 255,
    ):
        """Add a radial attraction that expires after a number of updates."""
        if not math.isfinite(acceleration) or acceleration < 0:
            raise ValueError("acceleration must be a finite non-negative value")
        if not isinstance(duration_updates, int) or duration_updates < 1:
            raise ValueError("duration_updates must be a positive integer")

        center_vector = pygame.Vector2(center)
        if not all(math.isfinite(coordinate) for coordinate in center_vector):
            raise ValueError("The gravity well center must be finite")

        self._gravity_wells.append(
            (center_vector, acceleration, duration_updates)
        )

    def clear_path(self):
        """Stop following the current path without changing velocity."""
        self._path.clear()
        self._path_index = 0
        self._path_update_count = 0

    def follow_along_path(
        self,
        points: list[tuple[float, float]],
        acceleration: float = 1,
        updates_per_point: int = 5,
        direction_change_multiplier: float = 2.0,
    ):
        """Accelerate along each path segment for a fixed number of updates."""
        if not math.isfinite(acceleration) or acceleration < 0:
            raise ValueError("acceleration must be a finite non-negative value")
        if not isinstance(updates_per_point, int) or updates_per_point < 1:
            raise ValueError("updates_per_point must be a positive integer")
        if (
            not math.isfinite(direction_change_multiplier)
            or direction_change_multiplier < 0
        ):
            raise ValueError(
                "direction_change_multiplier must be finite and non-negative"
            )

        path = [pygame.Vector2(point) for point in points]
        if any(
            not math.isfinite(coordinate)
            for point in path
            for coordinate in point
        ):
            raise ValueError("Path points must contain finite coordinates")

        self._path = path
        self._path_index = 0
        self._path_acceleration = acceleration
        self._path_direction_change_multiplier = direction_change_multiplier
        self._path_updates_per_point = updates_per_point
        self._path_update_count = 0
        if len(self._path) < 2:
            self.clear_path()

    def _apply_gravity_wells(self):
        active_wells = []
        for center, strength, remaining_updates in self._gravity_wells:
            direction = center - self.position
            if direction.length_squared() > 0:
                self.acceleration += direction.normalize() * strength
            remaining_updates -= 1
            if remaining_updates > 0:
                active_wells.append(
                    (center, strength, remaining_updates)
                )

        self._gravity_wells = active_wells

    def _accelerate_along_path_segment(self):
        if not self._path:
            return

        segment = (
            self._path[self._path_index + 1]
            - self._path[self._path_index]
        )
        if segment.length_squared() > 0:
            direction = segment.normalize()
            multiplier = 1.0
            if self._path_index > 0:
                previous_segment = (
                    self._path[self._path_index]
                    - self._path[self._path_index - 1]
                )
                if previous_segment.length_squared() > 0:
                    previous_direction = previous_segment.normalize()
                    if direction.dot(previous_direction) < 1 - 1e-6:
                        multiplier = self._path_direction_change_multiplier

            self.acceleration += (
                direction * self._path_acceleration * multiplier
            )

    def _advance_path(self):
        if not self._path:
            return

        self._path_update_count += 1
        if self._path_update_count < self._path_updates_per_point:
            return

        self._path_update_count = 0
        self._path_index += 1
        if self._path_index >= len(self._path) - 1:
            self.clear_path()
