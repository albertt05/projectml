"""Validate that the Sprint B report includes its required sections and diagram."""

from pathlib import Path

REPORT = Path(__file__).with_name("README.md")
REQUIRED_SECTIONS = [
    "# Project Sprint B — Final Report",
    "## Executive summary",
    "## 1. Project and contributors",
    "## 2. Coding environment",
    "## 3. Version control and CI",
    "## 4. Reproducibility, debugging, and experiment tracking",
    "## 5. Cloud and cost",
    "## 6. Deployment and monitoring",
    "## 7. Overall discussion",
    "## Module checklist",
    "## Submission checklist",
]
FORBIDDEN_PLACEHOLDERS = ["[fill in]", "[complete after", "[pending]", "TODO"]


def main() -> int:
    content = REPORT.read_text(encoding="utf-8")
    missing = [section for section in REQUIRED_SECTIONS if section not in content]
    missing_diagram = "```mermaid" not in content or "flowchart LR" not in content
    placeholders = [
        marker for marker in FORBIDDEN_PLACEHOLDERS if marker.casefold() in content.casefold()
    ]

    if missing or missing_diagram or placeholders:
        if missing:
            print("Missing report sections:", ", ".join(missing))
        if missing_diagram:
            print("The architecture diagram is missing or incomplete.")
        if placeholders:
            print("Unresolved placeholders found:", ", ".join(placeholders))
        return 1

    print(f"Sprint B report validated: {REPORT}")
    print(f"Checked {len(REQUIRED_SECTIONS)} required sections and the architecture diagram.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
