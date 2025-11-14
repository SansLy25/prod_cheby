from enum import Enum, auto


class DestinationTypeEnum(Enum):
    DOMESTIC = auto()
    INTERNATIONAL = auto()


class TravelTypeEnum(Enum):
    PLANE = auto()
    CAR = auto()
    TRAIN = auto()
