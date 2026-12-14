# NCERT Dataset Explorer

## Overview

A Python script that validates the NCERT Biology dataset for Class 11 and Class 12 using the official manifest and page registry.

## Setup

Required Python version: 3.12.10

Tested Python version: 3.12.7

Install the dependency:

```bash
python -m pip install pypdf
```

Download the NCERT Biology dataset from the official RAGUnderPressure repository instructions.

Keep the Class_11 and Class_12 folders inside the dataset directory. Download the official data/manifest.json and data/pages.jsonl files into a separate metadata folder.

## How to run

```bash
python explore_dataset.py "PATH_TO_DATASET" "PATH_TO_METADATA"
```

For the local setup with the script inside the dataset folder:

```bash
python explore_dataset.py . metadata
```

## Results

| Collection | PDFs | Pages |
|---|---:|---:|
| Class 11 | 19 | 252 |
| Class 12 | 13 | 228 |
| Total | 32 | 480 |

- Unique Page IDs: 480
- Duplicate Page IDs: 0
- Duplicate page positions: 0
- Missing page positions: 0
- Unexpected page positions: 0
- Page count mismatches: 0

## Empty-folder test

Create an empty folder and run:

```bash
mkdir empty_test
python explore_dataset.py empty_test metadata
```

The script reports all 32 missing PDFs and validation fails as expected. The original dataset remains unchanged.

## Dataset Source

https://github.com/opencodeiiita/RAGUnderPressure

The textbook PDFs are not included in this repository.
