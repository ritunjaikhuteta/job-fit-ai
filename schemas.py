"""
schemas.py — Shared Pydantic v2 models for all JobFit AI agents.
These models enforce strict JSON structure at every agent handoff.
"""

from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, Field


# ─────────────────────────────────────────────────────────────────────────────
# Resume / Profile
# ─────────────────────────────────────────────────────────────────────────────

class Education(BaseModel):
    degree: str = Field(description="Degree title, e.g. B.Sc Computer Science")
    institution: str = Field(description="University or college name")
    graduation_year: Optional[str] = Field(None, description="Year of graduation or expected year")
    gpa: Optional[str] = Field(None, description="GPA if mentioned")


class Project(BaseModel):
    name: str = Field(description="Project name or title")
    description: str = Field(description="What the project does")
    technologies: list[str] = Field(description="List of tech/tools used in this project")
    duration: Optional[str] = Field(None, description="Timeline or duration, e.g. Jan 2024 – Mar 2024")


class WorkExperience(BaseModel):
    company: str
    role: str
    duration: Optional[str] = None
    responsibilities: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)


class SkillSet(BaseModel):
    frontend: list[str] = Field(default_factory=list, description="Frontend technologies")
    backend: list[str] = Field(default_factory=list, description="Backend technologies")
    databases: list[str] = Field(default_factory=list, description="Databases and data stores")
    devops_cloud: list[str] = Field(default_factory=list, description="DevOps, CI/CD, cloud tools")
    languages: list[str] = Field(default_factory=list, description="Programming languages")
    tools_other: list[str] = Field(default_factory=list, description="Other tools, libraries, frameworks")


class ResumeProfile(BaseModel):
    """Strict schema output by the Profile Extractor Agent."""
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    summary: Optional[str] = Field(None, description="Professional summary if present")
    education: list[Education] = Field(default_factory=list)
    skills: SkillSet = Field(default_factory=SkillSet)
    work_experience: list[WorkExperience] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    all_skills_flat: list[str] = Field(
        default_factory=list,
        description="Flat deduplicated list of ALL skills/technologies for quick lookup"
    )


# ─────────────────────────────────────────────────────────────────────────────
# Job Description
# ─────────────────────────────────────────────────────────────────────────────

class JobDescription(BaseModel):
    """Strict schema output by the Job Scraper Agent."""
    job_title: str
    company: str
    location: Optional[str] = None
    job_type: Optional[str] = Field(None, description="Full-time / Part-time / Contract / Remote")
    mandatory_requirements: list[str] = Field(
        description="Must-have skills and qualifications explicitly required"
    )
    preferred_qualifications: list[str] = Field(
        default_factory=list,
        description="Nice-to-have skills the employer prefers"
    )
    responsibilities: list[str] = Field(
        default_factory=list,
        description="Key job responsibilities listed in the posting"
    )
    raw_text: Optional[str] = Field(None, description="Raw scraped text (for debugging)")


# ─────────────────────────────────────────────────────────────────────────────
# Fit Report (final output)
# ─────────────────────────────────────────────────────────────────────────────

class MatchedSkill(BaseModel):
    requirement: str = Field(description="Skill/requirement from the job posting")
    candidate_evidence: str = Field(description="Matching skill/project from the resume")
    match_confidence: str = Field(description="high | medium | low")


class GapItem(BaseModel):
    missing_skill: str = Field(description="Required skill not found in resume")
    importance: str = Field(description="critical | important | nice-to-have")
    suggested_action: str = Field(description="Short actionable advice to close this gap")


class FitReport(BaseModel):
    """Final output of the Matcher & Analyst Agent."""
    fit_score: int = Field(ge=0, le=100, description="Overall fit percentage 0–100")
    fit_summary: str = Field(description="2-3 sentence executive summary of the candidate's fit")
    matched_skills: list[MatchedSkill] = Field(default_factory=list)
    gap_analysis: list[GapItem] = Field(default_factory=list)
    recommended_projects_to_highlight: list[str] = Field(
        default_factory=list,
        description="Names of resume projects that best match the job"
    )
    cover_letter_draft: str = Field(description="Tailored cover letter draft (300-400 words)")


# ─────────────────────────────────────────────────────────────────────────────
# LangGraph State
# ─────────────────────────────────────────────────────────────────────────────

class PipelineState(BaseModel):
    """Shared state object passed between all LangGraph nodes."""
    resume_text: str = ""
    job_url: str = ""
    job_text_override: str = ""          # manual paste fallback
    resume_profile: Optional[ResumeProfile] = None
    job_description: Optional[JobDescription] = None
    fit_report: Optional[FitReport] = None
    error: Optional[str] = None
    scrape_method: str = "none"          # "firecrawl" | "beautifulsoup" | "manual"
