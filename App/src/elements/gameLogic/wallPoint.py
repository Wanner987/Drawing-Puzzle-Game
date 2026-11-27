class WallPoint:
    def __init__(self, 
        position : tuple[int, int], 
        color : str, 
        radius : float
    ):
        self.position = position
        self.color = color
        self.radius = radius