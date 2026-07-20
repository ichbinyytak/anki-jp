#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path


NAME_POS = {"专有名词"}


def normalize_text(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def display_word(entry):
    return entry.get("anki_kanji") or entry.get("kanji") or entry["word"]


def first_meaning(meaning):
    text = normalize_text(meaning)
    text = re.sub(r"^[（(][^）)]*[）)]", "", text).strip()
    first = re.split(r"[，；、;]", text)[0].strip()
    return first or text or "这个词"


def build_example(entry):
    term = display_word(entry)
    clean = term.replace("～", "")
    meaning = first_meaning(entry["meaning"])
    pos = entry.get("part_of_speech", "")

    if pos in NAME_POS:
        return f"{term}について調べました。", f"我查了关于{entry['meaning']}的资料。"

    if "名词" in pos and "动" not in pos and "形容词" not in pos:
        return f"{clean}について勉強します。", f"学习关于{meaning}的内容。"

    if "连词" in pos:
        return f"{entry['word']}、次の文を読みます。", f"{meaning}，接着读下一句。"

    return f"「{clean}」を使って文を作ります。", f"用“{clean}”造句。"


def convert_entry(entry):
    example, translation = build_example(entry)
    return {
        "word": normalize_text(entry["word"]),
        "kanji": normalize_text(entry.get("anki_kanji") or entry.get("kanji") or entry["word"]),
        "partOfSpeech": normalize_text(entry["part_of_speech"]),
        "example": normalize_text(example),
        "translation": normalize_text(translation),
        "pitch": normalize_text(entry.get("pitch", "")),
        "sourceMeaning": normalize_text(entry["meaning"]),
        "lessonSource": normalize_text(entry["lesson_source"]),
        "isRelatedWord": False,
        "starred": bool(entry.get("starred")),
        "sourceEntryIndex": entry["entry_index"],
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Build Anki JSON from cleaned PEP high-school Japanese 必修第一册 vocabulary.")
    parser.add_argument(
        "--input",
        default="anki-jp/sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_cleaned.json",
    )
    parser.add_argument(
        "--output",
        default="anki-jp/outputs/pep_hs_b1_full/pep_hs_b1_full.json",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    source = json.loads(Path(args.input).read_text(encoding="utf-8"))
    words = [convert_entry(entry) for entry in source["entries"]]
    payload = {
        "deckName": "人教版日语高一必修第一册词汇 Full 319 TTS",
        "modelName": "人教版日语高中词汇 TTS Model v1",
        "source": args.input,
        "wordCount": len(words),
        "notes": [
            "Generated from the cleaned SmartEdu official PDF text source.",
            "Examples are a safe draft set and can be improved over time.",
        ],
        "words": words,
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{output} generated with {len(words)} words.")


if __name__ == "__main__":
    main()
