import json
import sys
from pathlib import Path
from collections import Counter
from pypdf import PdfReader


def explore_dataset(pdf_folder, metadata_folder):

    with open(metadata_folder / "manifest.json", encoding="utf-8") as f:
        documents = json.load(f)

    with open(metadata_folder / "pages.jsonl", encoding="utf-8") as f:
        pages = [json.loads(line) for line in f if line.strip()]

    pdf_counts = {11: 0, 12: 0}
    page_counts = {11: 0, 12: 0}

    expected_ids = set()
    problems = []
    samples = {}

    for doc in documents:
        cls = doc["class"]
        chapter = doc["chapter_number"]
        name = doc["chapter_name"]
        filename = doc["file_name"]

        doc_id = doc["source_url"].split("/")[-1].replace(".pdf", "")

        path = pdf_folder / f"Class_{cls}" / "Biology" / filename

        if not path.is_file():
            problems.append(f"Missing PDF: {filename}")
            continue

        reader = PdfReader(path)
        total = len(reader.pages)

        pdf_counts[cls] += 1
        page_counts[cls] += total

        for number in range(1, total + 1):
            page_id = (
                f"ncert-bio-v1-C{cls}-BIO-"
                f"CH{chapter:02d}-{doc_id}-P{number:04d}"
            )
            expected_ids.add(page_id)

        if cls not in samples and total >= 2:
            samples[cls] = {
                "chapter": name,
                "filename": filename,
                "page_id": (
                    f"ncert-bio-v1-C{cls}-BIO-"
                    f"CH{chapter:02d}-{doc_id}-P0002"
                ),
                "text": reader.pages[1].extract_text() or ""
            }

    actual_ids = Counter(p["page_id"] for p in pages)

    duplicates = [
        pid for pid, count in actual_ids.items()
        if count > 1
    ]

    missing = expected_ids - set(actual_ids)
    unexpected = set(actual_ids) - expected_ids

    actual_pdfs = list(pdf_folder.rglob("*.pdf"))

    print("\n===== DATASET SUMMARY =====")

    for cls in [11, 12]:
        print(f"\nClass {cls}:")
        print("PDFs:", pdf_counts[cls])
        print("Pages:", page_counts[cls])

    print("\nTotal PDFs:", len(actual_pdfs))
    print("Total pages:", sum(page_counts.values()))
    print("Page ID entries:", len(pages))
    print("Unique Page IDs:", len(actual_ids))
    print("Duplicate Page IDs:", len(duplicates))
    print("Missing Page IDs:", len(missing))
    print("Unexpected Page IDs:", len(unexpected))

    for pid in duplicates:
        print("Duplicate:", pid)

    for pid in sorted(missing):
        print("Missing:", pid)

    for pid in sorted(unexpected):
        print("Unexpected:", pid)

    for problem in problems:
        print(problem)

    print("\n===== VALIDATION =====")

    if (
        len(actual_pdfs) == 32
        and sum(pdf_counts.values()) == 32
        and sum(page_counts.values()) == 480
        and len(actual_ids) == 480
        and not duplicates
        and not missing
        and not unexpected
        and not problems
    ):
        print("Dataset validation successful!")
    else:
        print("Dataset validation failed.")

    print("\n===== SAMPLE PAGES =====")

    for cls, sample in samples.items():
        print("\nClass:", cls)
        print("Chapter:", sample["chapter"])
        print("PDF:", sample["filename"])
        print("Physical page: 2")
        print("Page ID:", sample["page_id"])
        print("Extracted text:")
        print(sample["text"][:500])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python explore_dataset.py PDF_FOLDER METADATA_FOLDER")
        sys.exit(1)

    try:
        explore_dataset(Path(sys.argv[1]), Path(sys.argv[2]))
    except Exception as e:
        print("Error:", e)
        sys.exit(1)
