"""Fix dataset: swap generated_json ↔ reference_json, update notes, reference_status."""
import json
import re
import os

DATASET_DIR = r"d:\AI会议纪要助手\P2-AI产品设计\eval\dataset"

# Mapping: sample_id -> results .md filename
RESULTS_MAP = {
    "S001": "短会议1_产品周例会.md",
    "S002": "短会议2_技术突发问题排查.md",
    "S003": "短会议3_运营活动复盘.md",
    "S004": "长会议1_季度产品规划会.md",
    "S005": "长会议2_技术架构评审会.md",
    "S006": "长会议3_跨部门项目启动会.md",
    "S007": "复杂会议1_月度经营分析会.md",
    "S008": "复杂会议2_三方协同会.md",
}

RESULTS_DIR = r"d:\AI会议纪要助手\data\results"

# Notes cleanup: phrases to remove (JSON-quality judgments)
NOTES_REMOVE = {
    "S001": ["；owner字段全部使用角色名（前端/后端）而非具体人名，违反Owner强规则"],
    "S002": ["；owner使用角色名（运维、后端）"],
    "S003": [],  # All describe meeting text
    "S004": ["；owner含'赵强/HR'多人共享格式"],
    "S005": [],  # All describe meeting text
    "S006": [],  # All describe meeting text
    "S007": ["；大量行动项deadline为'待补充'—低保真度会议的代表"],
    "S008": ["；owner含'运营/产品/技术'多人角色格式"],
}


def extract_json_from_md(filepath):
    """Extract JSON block from a markdown file."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Find JSON code block
    match = re.search(r"```json\s*\n(.*?)\n```", content, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON block found in {filepath}")

    json_str = match.group(1)

    # Fix known issues in source JSON
    # S007: single-quote typo in confidence_basis
    json_str = json_str.replace(
        '"confidence_basis": "陈总明确下达任务\',',
        '"confidence_basis": "陈总明确下达任务",',
    )

    return json.loads(json_str)


def clean_notes(sample_id, notes):
    """Remove JSON-quality-judgment phrases from notes."""
    for phrase in NOTES_REMOVE.get(sample_id, []):
        notes = notes.replace(phrase, "")
    return notes


def main():
    for sample_id, md_filename in RESULTS_MAP.items():
        filepath = os.path.join(DATASET_DIR, f"{sample_id}.json")
        print(f"Processing {sample_id}...")

        # Read current dataset file
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Extract model output from data/results/
        results_path = os.path.join(RESULTS_DIR, md_filename)
        model_output = extract_json_from_md(results_path)

        # Swap: current generated_json → reference_json
        user_reference = data["generated_json"]

        # model output → generated_json
        data["generated_json"] = model_output
        data["reference_json"] = user_reference

        # Update reference_status
        data["meta"]["reference_status"] = "已标注"

        # Clean notes
        old_notes = data["meta"]["notes"]
        data["meta"]["notes"] = clean_notes(sample_id, old_notes)
        if old_notes != data["meta"]["notes"]:
            print(f"  Notes cleaned: '{old_notes}' -> '{data['meta']['notes']}'")

        # Write back
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  Done.")


if __name__ == "__main__":
    main()
    print("\nAll 8 samples fixed.")
