from collections.abc import Callable

from .drawing.regocnizableShapes import RecognizedShape


class EventManager:
    
    onQuitGame : list = []

    @classmethod
    def quitGame(cls):
        if len(cls.onQuitGame) != 0:
            for function in cls.onQuitGame:
                function()

    onSceneChange : list = []
    @classmethod
    def changeScene(cls, currentScene, nextScene):
        if len(cls.onSceneChange):
            for function in cls.onSceneChange:
                function(currentScene, nextScene)
    
    onShapeRecognized: list[Callable[[RecognizedShape], None]] = []

    @classmethod
    def shapeRecognized(cls, shape: RecognizedShape) -> None:
        for callback in cls.onShapeRecognized:
            callback(shape)

    # 