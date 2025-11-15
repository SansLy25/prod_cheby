from enum import Enum


class DestinationTypeEnum(Enum):
    DOMESTIC = "domestic"
    INTERNATIONAL = "international"


class TravelTypeEnum(Enum):
    PLANE = "plane"
    CAR = "car"
    TRAIN = "train"


class TravelPurposeEnum(Enum):
    CULTURE = "culture"
    ADVENTURE = "adventure"
    RELAXATION = "relaxation"
    BUSINESS = "business"
    NATURE = "nature"
    GASTRONOMY = "gastronomy"
    BEACH = "beach"
    SHOPPING = "shopping"
    ROMANTIC = "romantic"
    WELLNESS = "wellness"
