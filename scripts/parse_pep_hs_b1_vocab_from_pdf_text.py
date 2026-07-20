#!/usr/bin/env python3
import argparse
import csv
import json
import re
from pathlib import Path


PITCH = "⓪①②③④⑤⑥⑦⑧⑨"
KANJI_RE = re.compile(r"[\[［]\s*(?P<kanji>.+?)\s*[\]］]")
POS_RE = re.compile(r"[（(]\s*(?P<pos>[^()（）]+?)\s*[）)]")
LESSON_RE = re.compile(r"(?P<lesson>[1-4])\s*$")
ENTRY_START_RE = re.compile(rf"^\s*(?P<marker>[*☆])?\s*(?P<word>\S+)(?:\s+(?P<pitch>[{PITCH}]+))?\s+")


def normalize_space(text):
    return re.sub(r"\s+", " ", (text or "").replace("\f", " ")).strip()


def extract_vocab_text(full_text):
    start_match = re.search(r"词\s*汇\s*表\s+说明：", full_text)
    if not start_match:
        raise ValueError("Could not find the vocabulary appendix heading.")
    start = start_match.start()
    end = full_text.index("日中汉字对照表", start)
    return full_text[start:end]


def is_noise(line):
    text = normalize_space(line)
    if not text:
        return True
    if text in {"词 汇 表", "专有名词"}:
        return True
    if text.startswith("说明：") or text.startswith("1.") or text.startswith("2."):
        return True
    if re.fullmatch(r"[あ-んア-ンー]", text):
        return True
    if re.fullmatch(r"(付録\s*)?\d+", text):
        return True
    if re.fullmatch(r"\d+\s+日语\s+必修\s+1", text):
        return True
    return False


def split_entry_lines(vocab_text):
    entries = []
    for raw in vocab_text.splitlines():
        line = normalize_space(raw)
        if is_noise(line):
            continue
        if LESSON_RE.search(line):
            entries.append(line)
    return entries


def parse_entry(raw_entry):
    raw = normalize_space(raw_entry)
    lesson_match = LESSON_RE.search(raw)
    if not lesson_match:
        return None
    lesson_source = lesson_match.group("lesson")
    body = normalize_space(raw[: lesson_match.start()])

    start = ENTRY_START_RE.match(body)
    if not start:
        return None
    marker = start.group("marker") or ""
    word = start.group("word")
    pitch = normalize_space(start.group("pitch") or "")
    rest = normalize_space(body[start.end() :])

    kanji = ""
    kanji_match = KANJI_RE.search(rest)
    if kanji_match:
        kanji = normalize_space(kanji_match.group("kanji"))
        rest = normalize_space(rest[: kanji_match.start()] + " " + rest[kanji_match.end() :])

    pos = ""
    pos_match = POS_RE.search(rest)
    if pos_match:
        pos = normalize_space(pos_match.group("pos"))
        rest = normalize_space(rest[: pos_match.start()] + " " + rest[pos_match.end() :])

    if marker == "☆" and not pos:
        pos = "专有名词"

    meaning = normalize_space(rest)
    if not word or not meaning:
        return None

    return {
        "starred": marker == "*",
        "proper_name_marked": marker == "☆",
        "word": word,
        "pitch": pitch,
        "kanji": kanji,
        "part_of_speech": pos,
        "meaning": meaning,
        "lesson_source": lesson_source,
        "raw_entry": raw,
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Parse PEP high-school Japanese 必修第一册 vocabulary from PDF text.")
    parser.add_argument(
        "--input",
        default="anki-jp/sources/rj_jp_hs_b1/text/pep_japanese_hs_b1_smartedu_assets.txt",
    )
    parser.add_argument(
        "--output-tsv",
        default="anki-jp/sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_from_pdf_text.tsv",
    )
    parser.add_argument(
        "--output-json",
        default="anki-jp/sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_from_pdf_text.json",
    )
    parser.add_argument(
        "--raw-output",
        default="anki-jp/sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_raw_entries.txt",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    text = Path(args.input).read_text(encoding="utf-8")
    vocab_text = extract_vocab_text(text)
    raw_entries = split_entry_lines(vocab_text)
    entries = []
    failures = []
    for raw in raw_entries:
        entry = parse_entry(raw)
        if entry:
            entry["entry_index"] = len(entries) + 1
            entries.append(entry)
        else:
            failures.append(raw)

    fields = [
        "entry_index",
        "starred",
        "proper_name_marked",
        "word",
        "pitch",
        "kanji",
        "part_of_speech",
        "meaning",
        "lesson_source",
        "raw_entry",
    ]
    output_tsv = Path(args.output_tsv)
    output_tsv.parent.mkdir(parents=True, exist_ok=True)
    with output_tsv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(entries)

    payload = {
        "source": "SmartEdu official PDF text extraction",
        "sourcePdf": "anki-jp/sources/rj_jp_hs_b1/pdf/pep_japanese_hs_b1_smartedu_assets.pdf",
        "entryCount": len(entries),
        "parseFailureCount": len(failures),
        "entries": entries,
        "failures": failures,
    }
    Path(args.output_json).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path(args.raw_output).write_text("\n".join(raw_entries) + "\n", encoding="utf-8")
    print(f"Wrote {output_tsv} with {len(entries)} entries.")
    print(f"Wrote {args.output_json}; failures: {len(failures)}.")
    print(f"Wrote {args.raw_output} with {len(raw_entries)} raw entries.")
    if failures:
        print("First failures:")
        for failure in failures[:10]:
            print(failure)


if __name__ == "__main__":
    main()
