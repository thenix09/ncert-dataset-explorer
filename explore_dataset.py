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
    expected_positions = set()
    samples = {}

    page_ids = Counter(p["page_id"] for p in pages)

    positions = Counter(
        (p["document_id"], p["physical_page_number"])
        for p in pages
    )

    for doc in documents:
        cls = doc["class"]
        doc_id = doc["document_id"]
        expected = doc["physical_page_count"]
        filename = doc["pdf_filename"]

        path = pdf_folder / f"Class_{cls}" / "Biology" / filename

        for number in range(1, expected + 1):
            expected_positions.add((doc_id, number))

        if not path.is_file():
            problems.append(f"Missing PDF: {filename}")
            continue

        try:
            reader = PdfReader(path)
            actual = len(reader.pages)

            pdf_counts[cls] += 1
            page_counts[cls] += actual

            if actual != expected:
                problems.append(
                    f"Page count mismatch: {filename}, "
                    f"Expected: {expected}, Actual: {actual}"
                )

            if cls not in samples and actual >= 2:
                for page in pages:
                    if (
                        page["document_id"] == doc_id
                        and page["physical_page_number"] == 2
                    ):
                        samples[cls] = {
                            "chapter": doc["chapter_title"],
                            "filename": filename,
                            "document_id": doc_id,
                            "page_id": page["page_id"],
                            "text": reader.pages[1].extract_text() or ""
                        }
                        break

        except Exception as e:
            problems.append(f"Cannot read {filename}: {e}")

    duplicate_ids = [
        pid for pid, count in page_ids.items()
        if count > 1
    ]

    duplicate_positions = [
        pos for pos, count in positions.items()
        if count > 1
    ]

    missing = expected_positions - set(positions)
    extra = set(positions) - expected_positions

    for item in duplicate_ids:
        problems.append(f"Duplicate Page ID: {item}")

    for item in duplicate_positions:
        problems.append(f"Duplicate page position: {item}")

    for item in sorted(missing):
        problems.append(f"Missing page position: {item}")

    for item in sorted(extra):
        problems.append(f"Unexpected page position: {item}")

    print("\n===== DATASET SUMMARY =====")

    for cls in [11, 12]:
        print(f"\nClass {cls}:")
        print("PDFs:", pdf_counts[cls])
        print("Pages:", page_counts[cls])

    print("\nTotal PDFs:", sum(pdf_counts.values()))
    print("Total pages:", sum(page_counts.values()))
    print("Registry entries:", len(pages))
    print("Unique Page IDs:", len(page_ids))
    print("Duplicate Page IDs:", len(duplicate_ids))
    print("Duplicate page positions:", len(duplicate_positions))
    print("Missing page positions:", len(missing))
    print("Unexpected page positions:", len(extra))

    print("\n===== VALIDATION =====")

    if problems:
        for problem in problems:
            print(problem)
        print("Dataset validation failed.")

    elif (
        pdf_counts == {11: 19, 12: 13}
        and page_counts == {11: 252, 12: 228}
        and len(page_ids) == 480
    ):
        print("All PDF page counts match the manifest.")
        print("Dataset validation successful.")

    else:
        print("Dataset totals do not match expected totals.")

    print("\n===== SAMPLE PAGES =====")

    for cls, sample in samples.items():
        print("\nClass:", cls)
        print("Chapter:", sample["chapter"])
        print("PDF:", sample["filename"])
        print("Document ID:", sample["document_id"])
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
