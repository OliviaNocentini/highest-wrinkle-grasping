from enum import Enum


class StateMachine(Enum):
    CENTERING = 1  # move sideways until the grasp point is in the middle of the image
    APPROACHING = 2  # move towards the cloth
