
from pydantic import BaseModel, Field, ConfigDict, field_validator


class ProjectInput(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    project_name: str = Field(..., min_length=1)
    project_description: str = Field(..., min_length=1)
    clarification_answers: dict[str, str] = Field(
        default_factory=dict
    )

    @field_validator("clarification_answers")
    @classmethod
    def validate_clarification_answers(cls, answers):
        for question, answer in answers.items():
            if not question.strip():
                raise ValueError("Clarification question cannot be empty")

            if not answer.strip():
                raise ValueError("Clarification answer cannot be empty")

        return answers
