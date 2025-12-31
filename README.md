Filesystem Analyzer

A Python command-line tool that analyzes a directory and produces a structured report of file statistics, sizes, and duplicates.

---

Overview

Filesystem Analyzer is a lightweight CLI tool designed to inspect a directory and summarize its contents. It provides insights such as total file count, disk usage by file type, largest files, and optional duplicate detection using file hashing.

The project demonstrates core Python skills including filesystem traversal, argument parsing, hashing, and structured JSON output.

---

Features

- Recursively scans a directory
- Counts total files and aggregate disk usage
- Groups files by extension and size
- Identifies the largest files in a directory
- Optional duplicate detection using SHA-256 hashes
- Outputs results as a structured JSON report
- Supports skipping hidden files and directories

---

Project Structure

filesystem-analyzer/
├── README.md
├── requirements.txt
├── analyze.py
├── .gitignore
└── out/
    └── filesystem_report.json

- analyze.py contains the main analysis logic
- requirements.txt is intentionally empty (standard library only)
- out/ contains generated analysis reports (ignored by Git)

---

Running the Analyzer

1. Navigate to the project directory:

   cd filesystem-analyzer

2. Run a basic analysis (fast):

   python analyze.py --path /path/to/directory --skip-hidden

3. Run analysis with duplicate detection (slower):

   python analyze.py --path /path/to/directory --skip-hidden --hashes

---

Output

The analyzer generates a JSON report at:

out/filesystem_report.json

The report includes:
- Total file count
- Total disk usage (bytes and human-readable)
- File counts and sizes by extension
- Top 10 largest files
- Duplicate files (when hash mode is enabled)

---

Design Notes

- Hash-based duplicate detection is optional to avoid unnecessary performance overhead
- The tool uses only Python’s standard library for portability
- The CLI interface allows easy integration into scripts or workflows

---

Technologies Used

- Python (standard library)
- argparse
- pathlib
- hashlib
- JSON

---

Summary

This project demonstrates practical Python scripting, filesystem interaction, performance-aware design, and clean CLI tooling. It reflects common tasks encountered in systems programming, automation, and backend engineering workflows.