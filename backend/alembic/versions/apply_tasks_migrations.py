import json
from datetime import datetime, timedelta
from pathlib import Path

from alembic import op
from sqlalchemy.sql import table, column
from sqlalchemy import Integer, String, Boolean, Text, DateTime, Interval
from sqlalchemy.dialects.postgresql import JSONB


revision = "seed_task_templates"
down_revision = "8f7f7e7d8c3c"
branch_labels = None
depends_on = None


# -------------------------------
#   NEW due_delta parser
# -------------------------------
def parse_due_delta(value: str) -> datetime:
    """
    Формат строки: '-3H -30M 2D'
    Порядок не важен.
    Можно указывать только часть ('5H' или '-2D', etc).
    """

    if not isinstance(value, str):
        raise ValueError(f"due_delta must be string, got {type(value)}")

    parts = value.strip().split()

    days = 0
    hours = 0
    minutes = 0

    for part in parts:
        p = part.upper()

        if p.endswith("D"):
            days += int(p[:-1])
        elif p.endswith("H"):
            hours += int(p[:-1])
        elif p.endswith("M"):
            minutes += int(p[:-1])
        else:
            raise ValueError(f"Invalid due_delta part: {part}")

    delta = timedelta(days=days, hours=hours, minutes=minutes)
    return delta


def upgrade():
    conn = op.get_bind()

    task_template_table = table(
        "task_templates",
        column("id", Integer),
        column("title", String),
        column("description", Text),
        column("why_is_important", Text),
        column("is_common", Boolean),
        column("due_delta", Interval),
        column("active", Boolean),
        column("conditions", JSONB),
    )

    task_category_table = table(
        "task_categories_model",
        column("id", Integer),
        column("name", String),
    )

    task_template_categories_table = table(
        "task_template_categories",
        column("task_template_id", Integer),
        column("category_id", Integer),
    )

    seed_file = Path(__file__).resolve().parent.parent / "seeds" / "task_templates.json"
    data = json.loads(seed_file.read_text(encoding="utf-8"))

    for tpl in data:

        # ---- categories ----
        category_ids = []
        for cat_name in tpl.get("categories", []):
            res = conn.execute(
                task_category_table.select().where(
                    task_category_table.c.name == cat_name
                )
            ).fetchone()

            if res:
                cid = res.id
            else:
                cid = conn.execute(
                    task_category_table.insert()
                    .returning(task_category_table.c.id),
                    {"name": cat_name},
                ).scalar()

            category_ids.append(cid)

        # ---- task template ----
        tpl_id = conn.execute(
            task_template_table.insert()
            .returning(task_template_table.c.id),
            {
                "title": tpl["title"],
                "description": tpl["description"],
                "why_is_important": tpl.get("why_is_important"),
                "due_delta": parse_due_delta(tpl["due_delta"]),
                "active": tpl.get("active", True),
                "conditions": tpl.get("conditions", {}),
                "is_common": tpl["is_common"]
            },
        ).scalar()

        # ---- m2m ----
        for cid in category_ids:
            conn.execute(
                task_template_categories_table.insert(),
                {"task_template_id": tpl_id, "category_id": cid},
            )


from sqlalchemy import text

def downgrade():
    conn = op.get_bind()
    conn.execute(text("DELETE FROM task_template_categories"))
    conn.execute(text("DELETE FROM task_templates"))

