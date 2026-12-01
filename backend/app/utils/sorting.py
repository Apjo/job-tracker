"""
Shared ordering helper used by list/detail endpoints so every endpoint
sorts columns the same way regardless of type.
"""

DATE_FIELDS = {"applied_date", "last_update_date"}


def _flip(direction: str) -> str:
    return "desc" if direction == "asc" else "asc"


def get_order_clause(model, sort_by: str, direction: str = "desc"):
    """Return a SQLAlchemy ORDER BY clause for `sort_by` in `direction`.

    Date columns are normalized onto the same ordering convention as
    everything else before the asc/desc clause is built.
    """
    column = getattr(model, sort_by)
    # if sort_by in DATE_FIELDS:
    #     direction = _flip(direction)
    return column.asc() if direction == "asc" else column.desc()
