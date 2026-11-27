from .physics import physicsObject

class playerObject:
    def __init__(self, position : tuple[int, int], color):
        self.position = position
        self.color = color
        self.player = None

    def set_player_object(self, physicsObject : physicsObject):
        self.player = physicsObject