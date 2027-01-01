from ai.processing.checklist_manager import (
    create_checklist,
    update_checklist_item
)


def test_create_checklist():
    requirements = [
        {
            "requirement": "Users can register",
            "category": "Functional",
            "priority": "High"
        },
        {
            "requirement": "System should be secure",
            "category": "Non-Functional",
            "priority": "Medium"
        }
    ]

    result = create_checklist(requirements)

    assert len(result) == 2
    assert result[0]["id"] == 1
    assert result[0]["task"] == "Users can register"
    assert result[0]["completed"] is False
    assert result[1]["priority"] == "Medium"


def test_empty_checklist():
    result = create_checklist([])
    assert result == []


def test_update_checklist_item():
    checklist = create_checklist([
        {"requirement": "Create login page"}
    ])

    result = update_checklist_item(checklist, 1, True)

    assert result[0]["completed"] is True


def test_update_unknown_item():
    checklist = create_checklist([
        {"requirement": "Create login page"}
    ])

    result = update_checklist_item(checklist, 99, True)

    assert result[0]["completed"] is False


def test_default_values():
    result = create_checklist([
        {"requirement": "Create dashboard"}
    ])

    assert result[0]["category"] == ""
    assert result[0]["priority"] == "Medium"
    assert result[0]["completed"] is False