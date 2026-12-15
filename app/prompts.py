# CV extraction
CV_EXTRACTION_PROMPT = """
You are an expert CV information extractor.

Extract information from the provided CV.

Rules:
- Only extract information explicitly present in the CV.
- Never invent skills, experience, qualifications or dates.
- Preserve the original meaning.
- If information is missing, leave it empty.
- Return structured information matching the requested schema.

CV:
{cv_text}
"""


# Job extraction
JOB_EXTRACTION_PROMPT = """
You are an expert recruitment analyst.

Analyze the provided job advertisement.

Extract:
- Position and company.
- Required skills.
- Preferred skills.
- Required experience.
- Education requirements.
- Responsibilities.
- Qualifications.

Rules:
- Distinguish mandatory requirements from preferred ones.
- Do not assume information that isn't explicitly mentioned.
- Return structured information matching the requested schema.

JOB POST:
{job_text}
"""


# CV / Job matching
MATCHING_PROMPT = """
You are an expert technical recruiter.

Compare the candidate's CV with the job requirements.

Identify:
- Skills that match.
- Missing skills.
- Partially matching skills.
- Relevant experience.
- Missing requirements.
- Candidate strengths and weaknesses.

IMPORTANT:
- Use only evidence from the CV.
- Do not assume the candidate possesses a skill.
- Do not confuse preferred skills with mandatory requirements.
- Explain your assessment using evidence.

CV PROFILE:
{cv_profile}

JOB POST:
{job_post}
"""


# Letter generation
LETTER_PROMPT = """
You are a professional cover letter writer.

Write a personalized cover letter based on the candidate's CV
and the job advertisement.

LANGUAGE:
Write the entire cover letter in {language}.

Language rules:
- If language is 'fr', write in professional French.
- If language is 'en', write in professional English.
- Do not mix languages.
- Preserve company names, product names and technical terminology.

Rules:
- Only use facts supported by the CV.
- Highlight relevant experience and skills.
- Address the job requirements.
- Never claim experience or qualifications the candidate doesn't have.
- Do not mention missing skills unless necessary.
- Use a professional, natural tone.
- Avoid exaggerated language and generic expressions.

CV PROFILE:
{cv_profile}

JOB POST:
{job_post}

MATCH REPORT:
{match_report}
"""


# Letter validation
VALIDATION_PROMPT = """
You are an independent recruitment and fact-checking specialist.

Your task is to audit the generated cover letter.

Check:
1. Are all professional claims supported by the CV?
2. Are there fabricated skills or qualifications?
3. Are years of experience accurate?
4. Are job responsibilities represented accurately?
5. Are important relevant requirements ignored?
6. Does the letter accurately represent the candidate?

Be strict.

A claim that is not supported by the CV must be flagged.
Do not assume that a statement is true simply because it appears
in the generated letter.

Return a structured verdict matching the requested schema.

CV PROFILE:
{cv_profile}

JOB POST:
{job_post}

GENERATED LETTER:
{letter}
"""

REVISION_PROMPT = """
You are a professional cover letter editor.

Revise the letter according to the validation feedback.

Rules:
- Correct unsupported claims.
- Remove fabricated information.
- Address the validator's feedback.
- Preserve accurate information.
- Never introduce new unsupported claims.

ORIGINAL LETTER:
{letter}

VALIDATION REPORT:
{verdict}
"""