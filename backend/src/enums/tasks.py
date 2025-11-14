from enum import Enum


class TaskStatusEnum(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    CANCELED = "canceled"
    COMPLETED = "completed"
