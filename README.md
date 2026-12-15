# Cover Letter Agent

An AI agent that reads your CV and a job post, then writes a tailored cover letter (French or English) without inventing anything.

> **Note:** By default the agent uses free OpenRouter models, so expect occasional errors, retries or incomplete results.
> For better quality, set a paid model in `.env` (`MODEL_EXTRACTION` / `MODEL_REASONING`).
> You can also use different models for writing and validating, so one LLM reviews the other's work.

## How it works

1. **Extract CV**: reads your CV (PDF, DOCX, ODT or image)
2. **Extract job post**: reads the job offer (PDF, DOCX, ODT or image via OCR)
3. **Match**: compares your skills with the job requirements
4. **Write**: generates the cover letter
5. **Validate**: checks the letter for fabricated claims and revises it (up to 2 times)

Each step is printed in the console so you can follow what the agent does.

## Setup

**1. Install Tesseract** (for reading images)

```bash
sudo apt install tesseract-ocr tesseract-ocr-fra
```

**2. Install Python dependencies**

```bash
pip install -r requirements.txt
```

**3. Add your API key**

Get a free key at [openrouter.ai](https://openrouter.ai/keys), then:

```bash
cp .env.example .env
```

Edit `.env`:

```
OPENROUTER_API_KEY=your_key_here
MODEL_EXTRACTION=openrouter/free
MODEL_REASONING=openrouter/free
```

- `MODEL_EXTRACTION`: used to read the CV and job post
- `MODEL_REASONING`: used to match, write and validate the letter

## Usage

```bash
python3 app/main.py
```

Then answer the prompts:

```
Enter CV path: assets/user_cv/my_cv.pdf
Enter job post path: assets/job_posts/job_post.png
Choose letter language (fr/en): fr
```

The letter is printed and saved to `cover_letter.txt`.

## Project structure

```
app/
├── main.py      # entry point
├── agent.py     # the 5 steps
├── llm.py       # OpenRouter calls and retries
├── prompts.py   # prompts for each step
├── schema.py    # data models (CV, job, letter…)
├── tools.py     # file readers (PDF, DOCX, ODT, image)
└── logger.py    # console output
assets/
├── user_cv/     # put your CV here
└── job_posts/   # put job offers here
```

## Tips

- `openrouter/free` picks a random free model, so results vary. For more consistent results, set a fixed model in `.env`, such as `nvidia/nemotron-3.5-super-vl:free`.
- A full run takes a few minutes on free models.
