
import json
import sys
from pathlib import Path
from collections import Counter
from pypdf import PdfReader


def explore_dataset(pdf_folder, metadata_folder):
    with open(metadata_folder / "manifest.json", encoding="utf-8") as f:
        documents = json.load(f)["documents"]

    with open(metadata_folder / "pages.jsonl", encoding="utf-8") as f:
        pages = [json.loads(line) for line in f if line.strip()]

    pdf_counts = {11: 0, 12: 0}
    page_counts = {11: 0, 12: 0}
    problems = []

    page_ids = Counter(p["page_id"] for p in pages)

    positions = Counter(
        (p["document_id"], p["physical_page_number"])
        for p in pages
    )

    expected_positions = set()

    for doc in documents:
        cls = doc["class"]
        doc_id = doc["document_id"]
        expected = doc["physical_page_count"]

        path = pdf_folder / f"Class_{cls}" / "Biology" / doc["pdf_filename"]

        for number in range(1, expected + 1):
            expected_positions.add((doc_id, number))

        if not path.is_file():
            problems.append(f"Missing PDF: {path}")
            continue

        try:
            reader = PdfReader(path)
            actual = len(reader.pages)

            pdf_counts[cls] += 1
            page_counts[cls] += actual

            if actual != expected:
                problems.append(
                    f"Page count mismatch: {path.name}, "
                    f"expected {expected}, found {actual}"
                )

            if doc_id == "kebo101":
                print("The Living World:", actual, "pages")

        except Exception as e:
            problems.append(f"Cannot read {path.name}: {e}")

    missing = expected_positions - set(positions)
    extra = set(positions) - expected_positions

    duplicate_ids = [
        pid for pid, count in page_ids.items() if count > 1
    ]

    duplicate_positions = [
        pos for pos, count in positions.items() if count > 1
    ]

    print("\n===== DATASET SUMMARY =====")

    for cls in [11, 12]:
        print(f"Class {cls}:")
        print("PDFs:", pdf_counts[cls])
        print("Pages:", page_counts[cls])

    print("\nTotal PDFs:", sum(pdf_counts.values()))
    print("Total pages:", sum(page_counts.values()))
    print("Unique Page IDs:", len(page_ids))
    print("Duplicate Page IDs:", len(duplicate_ids))
    print("Duplicate page positions:", len(duplicate_positions))
    print("Missing pages:", len(missing))
    print("Unexpected pages:", len(extra))

    for item in duplicate_ids:
        problems.append(f"Duplicate Page ID: {item}")

    for item in duplicate_positions:
        problems.append(f"Duplicate page position: {item}")

    for item in sorted(missing):
        problems.append(f"Missing page: {item}")

    for item in sorted(extra):
        problems.append(f"Unexpected page: {item}")

    print("\n===== VALIDATION =====")

    if problems:
        for problem in problems:
            print(problem)
    elif (
        pdf_counts == {11: 19, 12: 13}
        and page_counts == {11: 252, 12: 228}
        and len(page_ids) == 480
    ):
        print("Dataset validation successful!")
    else:
        print("Dataset totals do not match expected totals.")

    print("\n===== SAMPLE PAGE REFERENCES =====")

    for cls in [11, 12]:
        doc = next(d for d in documents if d["class"] == cls)

        page = next(
            (p for p in pages
             if p["document_id"] == doc["document_id"]
             and p["physical_page_number"] == 2),
            None
        )

        if page:
            print("\nClass:", cls)
            print("Chapter:", doc["chapter_title"])
            print("PDF:", doc["pdf_filename"])
            print("Document ID:", doc["document_id"])
            print("Physical page:", page["physical_page_number"])
            print("Page ID:", page["page_id"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python explore_dataset.py PDF_FOLDER METADATA_FOLDER")
        sys.exit(1)

    try:
        explore_dataset(Path(sys.argv[1]), Path(sys.argv[2]))
    except (OSError, ValueError, KeyError) as e:
        print("Error:", e)
        sys.exit(1)
