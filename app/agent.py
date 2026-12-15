import json

import logger as log

from tools import parse_file
from llm import generate_structured, MODEL_EXTRACTION, MODEL_REASONING
from schema import CVProfile, JobPost, MatchReport, Letter, Verdict

from prompts import (
    CV_EXTRACTION_PROMPT,
    JOB_EXTRACTION_PROMPT,
    MATCHING_PROMPT,
    LETTER_PROMPT,
    VALIDATION_PROMPT,
    REVISION_PROMPT
)


def extract_cv(file_path: str) -> CVProfile:
    log.step(f"STEP 1/5 — Extract CV: {file_path}")
    extractor = parse_file(file_path)
    cv_text = extractor(file_path)
    log.tool(f"{extractor.__name__} → {len(cv_text)} chars: {log.preview(cv_text)}")

    if len(cv_text.strip()) < 100:
        raise ValueError(f"CV text extraction returned almost nothing ({len(cv_text)} chars)")

    prompt = CV_EXTRACTION_PROMPT.format(cv_text=cv_text)

    cv = generate_structured(
        prompt, CVProfile, model=MODEL_EXTRACTION,
        check=lambda c: None if (c.skills or c.experiences)
        else "no skills and no experiences extracted"
    )
    log.info(f"name={cv.full_name} | {len(cv.skills)} skills | "
             f"{len(cv.experiences)} experiences | {len(cv.education)} education")
    return cv


def extract_job(file_path: str) -> JobPost:
    log.step(f"STEP 2/5 — Extract job post: {file_path}")
    extractor = parse_file(file_path)
    job_text = extractor(file_path)
    log.tool(f"{extractor.__name__} → {len(job_text)} chars: {log.preview(job_text)}")

    if len(job_text.strip()) < 50:
        raise ValueError(f"Job text extraction returned almost nothing ({len(job_text)} chars)")

    prompt = JOB_EXTRACTION_PROMPT.format(job_text=job_text)

    job = generate_structured(
        prompt, JobPost, model=MODEL_EXTRACTION,
        check=lambda j: None if (j.required_skills or j.responsibilities or j.qualifications)
        else "no skills, responsibilities or qualifications extracted"
    )
    log.info(f"{job.position} @ {job.company} | {len(job.required_skills)} required skills | "
             f"{len(job.preferred_skills)} preferred")
    return job


def analyze_match(cv: CVProfile, job: JobPost) -> MatchReport:
    log.step("STEP 3/5 — Match CV against job")

    prompt = MATCHING_PROMPT.format(
        cv_profile=cv.model_dump_json(),
        job_post=job.model_dump_json()
    )

    match = generate_structured(prompt, MatchReport, model=MODEL_REASONING)
    log.info(f"matched={match.matched_skills}")
    log.info(f"missing={match.missing_skills}")
    return match


def generate_letter(cv, job, match, language):
    log.step(f"STEP 4/5 — Write cover letter ({language})")

    prompt = LETTER_PROMPT.format(
        cv_profile=cv.model_dump_json(),
        job_post=job.model_dump_json(),
        match_report=match.model_dump_json(),
        language=language
    )

    letter = generate_structured(prompt, Letter, model=MODEL_REASONING)
    log.info(f"subject: {letter.subject} | {len(letter.content)} chars")
    return letter


def validate_letter(
    cv: CVProfile,
    job: JobPost,
    letter: Letter
) -> Verdict:
    log.step("STEP 5/5 — Validate letter")

    prompt = VALIDATION_PROMPT.format(
        cv_profile=cv.model_dump_json(),
        job_post=job.model_dump_json(),
        letter=letter.model_dump_json()
    )

    verdict = generate_structured(prompt, Verdict, model=MODEL_REASONING)
    log.info(f"status={verdict.status} | fabricated={verdict.contains_fabricated_information} "
             f"| {len(verdict.unsupported_claims)} unsupported claims")
    return verdict


def revise_letter(letter: Letter, verdict: Verdict) -> Letter:
    log.step("REVISION — Rewrite letter using validator feedback")
    for instr in verdict.revision_instructions:
        log.info(f"instruction: {instr}")

    prompt = REVISION_PROMPT.format(
        letter=letter.model_dump_json(),
        verdict=verdict.model_dump_json()
    )

    letter = generate_structured(prompt, Letter, model=MODEL_REASONING)
    log.info(f"subject: {letter.subject} | {len(letter.content)} chars")
    return letter


def run_agent(cv_path: str, job_path: str, language: str):

    cv = extract_cv(cv_path)
    job = extract_job(job_path)

    match = analyze_match(cv, job)

    letter = generate_letter(cv, job, match, language)

    max_revisions = 2

    for attempt in range(max_revisions + 1):

        log.info(f"validation round {attempt + 1}/{max_revisions + 1}")
        verdict = validate_letter(cv, job, letter)

        if verdict.status == "approved":
            log.ok("letter approved")
            break

        if verdict.status == "rejected":
            log.warn("letter rejected by validator, stopping")
            break

        if attempt < max_revisions:
            letter = revise_letter(letter, verdict)

    log.step("DONE")

    return {
        "cv": cv,
        "job": job,
        "match": match,
        "letter": letter,
        "verdict": verdict
    }