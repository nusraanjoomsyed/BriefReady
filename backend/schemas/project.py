"""Shared field rules and the AI output contract."""

PROJECT_FIELDS = {"name": 150, "description": 10000}  # field: max length
PRIORITIES = {"High", "Medium", "Low"}
STATUSES = {"Confirmed", "Unclear", "Missing"}
ANALYSIS_LISTS = ("requirements", "vague_expressions", "unresolved_decisions",
                  "dependencies", "conflicts", "questions", "deliverables",
                  "to_be_confirmed")
