from typing import Any


def create_checklist(requirements: list) -> list:
    checklist = []

    for index, item in enumerate(requirements, start=1):
        checklist.append({
            "id": index,
            "task": item.get("requirement", ""),
            "category": item.get("category", ""),
            "priority": item.get("priority", "Medium"),
            "completed": False
        })

    return checklist


def update_checklist_item(
    checklist: list,
    item_id: int,
    completed: bool
) -> list:

    for item in checklist:
        if item["id"] == item_id:
            item["completed"] = completed
            break

    return checklist
