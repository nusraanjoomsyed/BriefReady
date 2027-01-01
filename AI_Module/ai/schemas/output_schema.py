
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


Priority = Literal["High", "Medium", "Low"]
Category = Literal["Functional", "Non-Functional"]


class StrictModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )


class Requirement(StrictModel):
    requirement: str = Field(min_length=1)
    category: Category
    priority: Priority


class Ambiguity(StrictModel):
    requirement: str = Field(min_length=1)
    issue: str = Field(min_length=1)
    missing_detail: str = Field(min_length=1)


class Contradiction(StrictModel):
    requirement_1: str = Field(min_length=1)
    requirement_2: str = Field(min_length=1)
    explanation: str = Field(min_length=1)


class Dependency(StrictModel):
    requirement: str = Field(min_length=1)
    depends_on: str = Field(min_length=1)
    explanation: str = Field(min_length=1)


class ClarificationQuestion(StrictModel):
    question: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    priority: Priority


class AnalysisOutput(StrictModel):
    requirements: list[Requirement] = Field(default_factory=list)
    ambiguities: list[Ambiguity] = Field(default_factory=list)
    contradictions: list[Contradiction] = Field(default_factory=list)
    dependencies: list[Dependency] = Field(default_factory=list)
    clarification_questions: list[ClarificationQuestion] = Field(
        default_factory=list
    )
