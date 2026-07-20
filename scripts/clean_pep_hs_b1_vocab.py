#!/usr/bin/env python3
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path


POS_TOKEN_LABELS = {
    "名": "名词",
    "副": "副词",
    "叹": "叹词",
    "连": "连词",
    "连体": "连体词",
    "量": "量词",
    "前缀": "前缀",
    "后缀": "后缀",
    "专有名词": "专有名词",
}


def normalize_space(text):
    return re.sub(r"\s+", " ", (text or "").strip())


def normalize_pitch(text):
    return normalize_space(text)


def normalize_meaning(text):
    text = normalize_space(text)
    text = text.replace(" ;", ";").replace("; ", "；").replace(";", "；")
    text = text.replace("； ", "；").replace("， ", "，")
    return text


def normalize_pos_raw(text):
    text = normalize_space(text)
    text = text.replace("１", "1").replace("２", "2").replace("３", "3")
    text = text.replace("·", "・")
    text = re.sub(r"动\s*([123])", r"动\1", text)
    text = re.sub(r"(动[123])\s+([自他]+)", r"\1\2", text)
    text = re.sub(r"形\s*([12])", r"形\1", text)
    return text


def normalize_pos_piece(piece):
    piece = normalize_pos_raw(piece)
    if piece in POS_TOKEN_LABELS:
        return POS_TOKEN_LABELS[piece]
    verb_match = re.fullmatch(r"动([123])([自他]+)?", piece)
    if verb_match:
        group = {"1": "一类", "2": "二类", "3": "三类"}[verb_match.group(1)]
        transitivity = verb_match.group(2) or ""
        if transitivity == "自":
            return f"{group}自动词"
        if transitivity == "他":
            return f"{group}他动词"
        if transitivity in {"自他", "他自"}:
            return f"{group}自动词・他动词"
        return f"{group}动词"
    adjective_match = re.fullmatch(r"形([12])", piece)
    if adjective_match:
        return "い形容词" if adjective_match.group(1) == "1" else "な形容词"
    return piece


def normalize_part_of_speech(text):
    raw = normalize_pos_raw(text)
    labels = []
    for piece in [p.strip() for p in raw.split("・") if p.strip()]:
        label = normalize_pos_piece(piece)
        if label and label not in labels:
            labels.append(label)
    return "・".join(labels)


def bool_from_text(text):
    return str(text).strip().lower() == "true"


def clean_row(row):
    lesson = normalize_space(row["lesson_source"])
    word = normalize_space(row["word"]).lstrip("*＊☆").strip()
    kanji = normalize_space(row["kanji"])
    pos_raw = normalize_pos_raw(row["part_of_speech"])
    return {
        "entry_index": int(row["entry_index"]),
        "word": word,
        "pitch": normalize_pitch(row["pitch"]),
        "kanji": kanji,
        "anki_kanji": kanji or word,
        "part_of_speech_raw": pos_raw,
        "part_of_speech": normalize_part_of_speech(pos_raw),
        "meaning": normalize_meaning(row["meaning"]),
        "lesson_source": f"必修1-{lesson}",
        "lesson": lesson,
        "starred": bool_from_text(row["starred"]),
        "proper_name_marked": bool_from_text(row["proper_name_marked"]),
        "raw_entry": normalize_space(row["raw_entry"]),
    }


def find_quality_issues(entries):
    issues = []
    exact_keys = Counter(
        (e["word"], e["kanji"], e["part_of_speech_raw"], e["meaning"], e["lesson_source"]) for e in entries
    )
    word_kanji_lesson = Counter((e["word"], e["kanji"], e["lesson_source"]) for e in entries)
    for entry in entries:
        reasons = []
        if not entry["word"]:
            reasons.append("blank_word")
        if not entry["meaning"]:
            reasons.append("blank_meaning")
        if not entry["part_of_speech"]:
            reasons.append("blank_or_unknown_pos")
        if not entry["lesson"]:
            reasons.append("blank_lesson")
        if exact_keys[(entry["word"], entry["kanji"], entry["part_of_speech_raw"], entry["meaning"], entry["lesson_source"])] > 1:
            reasons.append("exact_duplicate")
        if word_kanji_lesson[(entry["word"], entry["kanji"], entry["lesson_source"])] > 1:
            reasons.append("same_word_kanji_lesson")
        if reasons:
            issues.append(
                {
                    "entry_index": entry["entry_index"],
                    "word": entry["word"],
                    "kanji": entry["kanji"],
                    "lesson_source": entry["lesson_source"],
                    "issues": reasons,
                    "raw_entry": entry["raw_entry"],
                }
            )
    return issues


def write_tsv(path, entries):
    fields = [
        "entry_index",
        "word",
        "pitch",
        "kanji",
        "anki_kanji",
        "part_of_speech",
        "part_of_speech_raw",
        "meaning",
        "lesson_source",
        "lesson",
        "starred",
        "proper_name_marked",
        "raw_entry",
    ]
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(entries)


def parse_args():
    parser = argparse.ArgumentParser(description="Clean PEP high-school Japanese 必修第一册 parsed vocabulary.")
    parser.add_argument(
        "--input",
        default="anki-jp/sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_from_pdf_text.tsv",
    )
    parser.add_argument(
        "--output-tsv",
        default="anki-jp/sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_cleaned.tsv",
    )
    parser.add_argument(
        "--output-json",
        default="anki-jp/sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_cleaned.json",
    )
    parser.add_argument(
        "--report",
        default="anki-jp/sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_cleaning_report.json",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    with Path(args.input).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    entries = [clean_row(row) for row in rows]
    issues = find_quality_issues(entries)
    write_tsv(args.output_tsv, entries)
    payload = {
        "source": "人教版日语必修第一册 SmartEdu official PDF text extraction",
        "input": args.input,
        "entryCount": len(entries),
        "qualityIssueCount": len(issues),
        "entries": entries,
        "qualityIssues": issues,
    }
    Path(args.output_json).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report = {
        "entryCount": len(entries),
        "blankWordCount": sum(not e["word"] for e in entries),
        "blankPitchCount": sum(not e["pitch"] for e in entries),
        "blankKanjiCount": sum(not e["kanji"] for e in entries),
        "blankMeaningCount": sum(not e["meaning"] for e in entries),
        "qualityIssueCount": len(issues),
        "lessonCounts": dict(Counter(e["lesson_source"] for e in entries).most_common()),
        "qualityIssues": issues,
    }
    Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output_tsv} with {len(entries)} entries.")
    print(f"Wrote {args.output_json}.")
    print(f"Wrote {args.report} with {len(issues)} quality issue rows.")


if __name__ == "__main__":
    main()
