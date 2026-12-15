from pydantic import BaseModel, Field
from typing import Optional, Literal


# Letter language

# CV PROFILE
class Experience(BaseModel):
    company: Optional[str] = None
    position: str
    description: list[str] = Field(default_factory=list)
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class Education(BaseModel):
    institution: Optional[str] = None
    degree: str
    field: Optional[str] = None
    graduation_date: Optional[str] = None


class CVProfile(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None

    summary: Optional[str] = None

    skills: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)

    experiences: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)

    certifications: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)


# JOB POST

class JobPost(BaseModel):
    company: Optional[str] = None
    position: str
    location: Optional[str] = None

    description: Optional[str] = None

    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)

    required_experience: Optional[str] = None
    required_education: Optional[str] = None

    responsibilities: list[str] = Field(default_factory=list)
    qualifications: list[str] = Field(default_factory=list)


# MATCH REPORT
class MatchReport(BaseModel):
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    partially_matched_skills: list[str] = Field(default_factory=list)

    relevant_experience: list[str] = Field(default_factory=list)
    missing_requirements: list[str] = Field(default_factory=list)

    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)

    overall_assessment: str


# LETTER

class Letter(BaseModel):
    recipient: Optional[str] = None
    subject: str
    content: str



class Verdict(BaseModel):
    status: Literal["approved", "needs_revision", "rejected"]

    contains_fabricated_information: bool

    unsupported_claims: list[str] = Field(default_factory=list)
    missing_requirements: list[str] = Field(default_factory=list)

    feedback: list[str] = Field(default_factory=list)
    revision_instructions: list[str] = Field(default_factory=list)