import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ai.schemas.input_schema import ProjectInput
from ai.pipeline import analyze_project


project = ProjectInput(
    project_name="Smart Campus Management System",
    project_description="""
    Develop a web-based Smart Campus Management System for
    students, faculty, and administrators.

    Students should be able to view attendance, marks, and announcements.

    Faculty should be able to upload marks and update attendance.

    Administrators should manage student and faculty accounts.

    The system must work completely offline.

    All student information must synchronize with a central cloud
    database in real time.

    Users should receive notifications instantly.

    The application should be fast and user-friendly.

    The system should support 5000 simultaneous users.

    Only administrators are allowed to modify student records.

    Faculty should be able to update attendance and marks.
    """
)


if __name__ == "__main__":
    result = analyze_project(project)
    print(result)
