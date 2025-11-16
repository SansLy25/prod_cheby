from typing import Annotated

from fastapi import Query

from src.enums.tasks import TaskStatusEnum


class TaskFilterParams:
    def __init__(
        self,
        page: int = 1,
        size: int = 50,
        status: TaskStatusEnum | None = None,
        categories_ids: Annotated[list[int] | None, Query()] = None,
    ) -> None:
        self.page = page
        self.size = size
        self.status = status
        self.categories_ids = categories_ids
