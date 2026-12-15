from agent import run_agent


def main():

    print("===== COVER LETTER AGENT =====")

    cv_path = input("Enter CV path: ")
    job_path = input("Enter job post path: ")

    language = input("Choose letter language (fr/en): ").lower().strip()

    if language not in ["fr", "en"]:
        raise ValueError("Unsupported language. Choose 'fr' or 'en'.")

    result = run_agent(cv_path, job_path, language)

    letter = result["letter"]
    verdict = result["verdict"]

    print("\n===== MATCH REPORT =====")
    print(result["match"].model_dump_json(indent=2))

    print("\n===== VALIDATION =====")
    print(verdict.model_dump_json(indent=2))

    print("\n===== GENERATED LETTER =====")
    print(letter.content)

    # Save letter
    with open("cover_letter.txt", "w", encoding="utf-8") as file:
        file.write(letter.content)

    print("\nLetter saved to cover_letter.txt")


if __name__ == "__main__":
    main()