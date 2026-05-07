#!/usr/bin/env python3
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path


GRADE_NAMES = {
    "七": 7,
    "八": 8,
    "九": 9,
}

POS_TOKEN_LABELS = {
    "名": "名词",
    "副": "副词",
    "叹": "叹词",
    "连": "连词",
    "连体": "连体词",
    "量": "量词",
    "词组": "词组",
    "前缀": "前缀",
    "后缀": "后缀",
    "人名": "人名",
    "地名": "地名",
    "国名": "国名",
    "站名": "站名",
    "寺名": "寺名",
    "鸟名": "鸟名",
    "浴池名": "浴池名",
    "书名": "书名",
    "狗名": "狗名",
    "餐厅名": "餐厅名",
    "猫名": "猫名",
    "学校名": "学校名",
    "机器人名": "机器人名",
    "建筑名": "建筑名",
}


def normalize_space(text):
    return re.sub(r"\s+", " ", (text or "").strip())


def normalize_pitch(text):
    return normalize_space(text).replace(" - ", "-")


def normalize_word(text):
    return normalize_space(text).lstrip("*＊").strip()


def normalize_kanji(text):
    return normalize_space(text).replace(" - ", "-")


def normalize_meaning(text):
    text = normalize_space(text)
    text = text.replace("( ", "(").replace(" )", ")")
    text = text.replace("（ ", "（").replace(" ）", "）")
    text = text.replace(" ;", ";").replace("; ", "；").replace(";", "；")
    text = text.replace("； ", "；").replace("， ", "，")
    return text


def normalize_pos_raw(text):
    text = normalize_space(text)
    text = text.replace("１", "1").replace("２", "2").replace("３", "3")
    text = re.sub(r"动\s*([123])", r"动\1", text)
    text = re.sub(r"(动[123])\s+([自他]+)", r"\1\2", text)
    text = re.sub(r"形\s*([12])", r"形\1", text)
    return text


def normalize_pos_piece(piece):
    piece = normalize_pos_raw(piece)
    if not piece:
        return ""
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

    return POS_TOKEN_LABELS.get(piece, piece)


def normalize_part_of_speech(text):
    raw = normalize_pos_raw(text)
    pieces = [p.strip() for p in raw.split("・") if p.strip()]
    labels = []
    for piece in pieces:
        label = normalize_pos_piece(piece)
        if label and label not in labels:
            labels.append(label)
    return "・".join(labels)


def parse_lesson_source(text):
    raw = normalize_space(text)
    related = raw.endswith("▿")
    clean = raw[:-1] if related else raw
    match = re.fullmatch(r"([七八九])-((?:彩页)?[0-9]+)(?:-([a-z]))?", clean)
    lesson_info = {
        "lesson_source": clean,
        "is_related_word": related,
        "grade": None,
        "grade_cn": "",
        "lesson": "",
        "lesson_part": "",
    }
    if match:
        lesson_info.update(
            {
                "grade": GRADE_NAMES[match.group(1)],
                "grade_cn": match.group(1),
                "lesson": match.group(2),
                "lesson_part": match.group(3) or "",
            }
        )
    return lesson_info


def bool_from_text(text):
    return str(text).strip().lower() == "true"


def load_rows(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def clean_row(row):
    lesson = parse_lesson_source(row["lesson_source"])
    word = normalize_word(row["word"])
    kanji = normalize_kanji(row["kanji"])
    pos_raw = normalize_pos_raw(row["part_of_speech"])
    cleaned = {
        "entry_index": int(row["entry_index"]),
        "word": word,
        "pitch": normalize_pitch(row["pitch"]),
        "kanji": kanji,
        "part_of_speech_raw": pos_raw,
        "part_of_speech": normalize_part_of_speech(pos_raw),
        "meaning": normalize_meaning(row["meaning"]),
        "lesson_source": lesson["lesson_source"],
        "grade": lesson["grade"],
        "grade_cn": lesson["grade_cn"],
        "lesson": lesson["lesson"],
        "lesson_part": lesson["lesson_part"],
        "is_related_word": lesson["is_related_word"],
        "starred": bool_from_text(row["starred"]),
        "raw_entry": normalize_space(row["raw_entry"]),
    }
    cleaned["anki_kanji"] = cleaned["kanji"] or cleaned["word"]
    return cleaned


def find_quality_issues(entries):
    issues = []
    exact_keys = Counter(
        (
            e["word"],
            e["kanji"],
            e["part_of_speech_raw"],
            e["meaning"],
            e["lesson_source"],
            e["is_related_word"],
        )
        for e in entries
    )
    word_kanji_lesson = Counter((e["word"], e["kanji"], e["lesson_source"], e["is_related_word"]) for e in entries)

    for entry in entries:
        entry_issues = []
        if not entry["word"]:
            entry_issues.append("blank_word")
        if not entry["part_of_speech"]:
            entry_issues.append("blank_or_unknown_pos")
        if not entry["meaning"]:
            entry_issues.append("blank_meaning")
        if not entry["lesson_source"] or entry["grade"] is None:
            entry_issues.append("lesson_parse_failed")
        exact_key = (
            entry["word"],
            entry["kanji"],
            entry["part_of_speech_raw"],
            entry["meaning"],
            entry["lesson_source"],
            entry["is_related_word"],
        )
        if exact_keys[exact_key] > 1:
            entry_issues.append("exact_duplicate")
        loose_key = (entry["word"], entry["kanji"], entry["lesson_source"], entry["is_related_word"])
        if word_kanji_lesson[loose_key] > 1:
            entry_issues.append("same_word_kanji_lesson")
        if entry_issues:
            issues.append(
                {
                    "entry_index": entry["entry_index"],
                    "word": entry["word"],
                    "kanji": entry["kanji"],
                    "lesson_source": entry["lesson_source"],
                    "issues": entry_issues,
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
        "grade",
        "grade_cn",
        "lesson",
        "lesson_part",
        "is_related_word",
        "starred",
        "raw_entry",
    ]
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(entries)


def write_json(path, entries, issues, input_path):
    payload = {
        "source": "人教版日语九年级全一册 SmartEdu official PDF text extraction",
        "input": str(input_path),
        "entryCount": len(entries),
        "qualityIssueCount": len(issues),
        "notes": [
            "This cleaned file is derived from the official PDF text layer.",
            "kanji preserves the textbook kanji/spelling column; anki_kanji falls back to word when kanji is blank.",
            "lesson_source removes the related-word marker; is_related_word stores whether the original source had ▿.",
        ],
        "entries": entries,
        "qualityIssues": issues,
    }
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_report(path, entries, issues, input_path, output_tsv, output_json):
    duplicate_word_kanji_lesson = [
        {
            "count": count,
            "word": key[0],
            "kanji": key[1],
            "lesson_source": key[2],
            "is_related_word": key[3],
        }
        for key, count in Counter((e["word"], e["kanji"], e["lesson_source"], e["is_related_word"]) for e in entries).items()
        if count > 1
    ]
    pos_counts = Counter(e["part_of_speech_raw"] for e in entries)
    grade_counts = Counter(e["grade_cn"] for e in entries)
    report = {
        "input": str(input_path),
        "outputs": {
            "tsv": str(output_tsv),
            "json": str(output_json),
        },
        "entryCount": len(entries),
        "blankWordCount": sum(not e["word"] for e in entries),
        "blankKanjiCount": sum(not e["kanji"] for e in entries),
        "blankMeaningCount": sum(not e["meaning"] for e in entries),
        "relatedWordCount": sum(e["is_related_word"] for e in entries),
        "starredCount": sum(e["starred"] for e in entries),
        "qualityIssueCount": len(issues),
        "duplicateWordKanjiLesson": duplicate_word_kanji_lesson,
        "partOfSpeechRawCounts": dict(pos_counts.most_common()),
        "gradeCounts": dict(sorted(grade_counts.items())),
        "qualityIssues": issues,
    }
    Path(path).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(description="Clean the PEP Japanese 7-9 vocabulary parsed from official PDF text.")
    parser.add_argument(
        "--input",
        default="anki-jp/sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_from_pdf_text.tsv",
    )
    parser.add_argument(
        "--output-tsv",
        default="anki-jp/sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaned.tsv",
    )
    parser.add_argument(
        "--output-json",
        default="anki-jp/sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaned.json",
    )
    parser.add_argument(
        "--report",
        default="anki-jp/sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaning_report.json",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    input_path = Path(args.input)
    entries = [clean_row(row) for row in load_rows(input_path)]
    issues = find_quality_issues(entries)
    write_tsv(args.output_tsv, entries)
    write_json(args.output_json, entries, issues, input_path)
    write_report(args.report, entries, issues, input_path, args.output_tsv, args.output_json)
    print(f"Wrote {args.output_tsv} with {len(entries)} entries.")
    print(f"Wrote {args.output_json}.")
    print(f"Wrote {args.report} with {len(issues)} quality issue rows.")


if __name__ == "__main__":
    main()
