from .physics.physicsObject import PhysicsObject
from .layout import Layout
from .physics.collisionManager import collisionManager
from .wall import Wall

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

        self.physics_objects = [playerObject]
        self.collisions: list[tuple[Wall, list[tuple[int, int]]]] = []

        self.is_running = True
        self.is_won = False
        self.is_lost = False

    def handle_input(self, event):
        """Handles gameplay-related input."""
        pass

    def update(self, delta_time: float):
        """Coordinates a complete gameplay update."""
        self.physics_update(delta_time)
        self.check_game_state()

    def physics_update(self, delta_time: float):
        """Updates physics objects and checks for wall collisions."""
        for obj in self.physics_objects:
            obj.update(delta_time)

        self.check_collisions()

    def check_collisions(self) -> list[tuple[Wall, list[tuple[int, int]]]]:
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