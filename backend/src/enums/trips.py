from enum import Enum, auto


class DestinationTypeEnum(Enum):
    DOMESTIC = "domestic"
    INTERNATIONAL = "international"


class TravelTypeEnum(Enum):
    PLANE = "plane"
    CAR = "car"
    TRAIN = "train"
