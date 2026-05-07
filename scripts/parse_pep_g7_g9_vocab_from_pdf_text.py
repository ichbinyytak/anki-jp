#!/usr/bin/env python3
import argparse
import csv
import json
import re
from pathlib import Path


PITCH = "⓪①②③④⑤⑥⑦⑧⑨"
LESSON_RE = re.compile(r"(七|八|九|7|8|9)\s*-\s*([0-9]+(?:-[a-z])?|彩页\s*[0-9]+)\s*(▿)?")
ENTRY_START_RE = re.compile(rf"^\s*(?P<star>\*)?\s*(?P<word>[^\s\[\]［］()（）]+?)(?P<pitch>[{PITCH}]+(?:\s*-\s*[{PITCH}]+)?)?\s+")
KANJI_RE = re.compile(r"[\[［]\s*(?P<kanji>.+?)\s*[\]］]")
POS_RE = re.compile(r"[（(]\s*(?P<pos>[^()（）]+?)\s*[）)]")
NAME_ENTRY_RE = re.compile(
    rf"^\s*(?P<star>\*)?\s*(?P<word>[^\s\[\]［］()（）]+?)(?P<pitch>[{PITCH}]+(?:\s*-\s*[{PITCH}]+)?)?\s+"
    r"[\[［]\s*(?P<kanji>.+?)\s*[\]］]\s+"
    r"(?P<meaning>.+?)\s+"
    r"(?P<lesson>(?:七|八|九|7|8|9)\s*-\s*(?:[0-9]+(?:-[a-z])?|彩页\s*[0-9]+)\s*▿?)\s*$"
)


def normalize_space(text):
    return re.sub(r"\s+", " ", (text or "").strip())


def normalize_lesson(text):
    text = (text or "").strip()
    match = LESSON_RE.search(text)
    if not match:
        return "", text
    grade = {"7": "七", "8": "八", "9": "九"}.get(match.group(1), match.group(1))
    lesson_no = re.sub(r"\s+", "", match.group(2))
    lesson = f"{grade}-{lesson_no}"
    if match.group(3):
        lesson += "▿"
    before = text[: match.start()]
    after = text[match.end() :]
    return lesson, normalize_space(before + " " + after)


def extract_vocab_text(full_text):
    match = re.search(r"七～九年级词汇表\s+说明：", full_text)
    if not match:
        raise ValueError("Could not find the main vocabulary appendix heading.")
    start = match.start()
    end = full_text.index("七～九年级日中汉字对照表", start)
    return full_text[start:end]


def is_section_or_noise(line):
    stripped = line.strip()
    if not stripped:
        return True
    if stripped in {"七～九年级词汇表"}:
        return True
    if stripped.startswith("说明：") or stripped.startswith("1.") or stripped.startswith("2") or stripped.startswith("3"):
        return True
    if re.fullmatch(r"[ぁ-ゖァ-ヺー]", stripped):
        return True
    if re.fullmatch(r"\d+", stripped):
        return True
    return False


def looks_like_entry(line):
    if not ENTRY_START_RE.match(line):
        return False
    return bool((POS_RE.search(line) or NAME_ENTRY_RE.match(line)) and LESSON_RE.search(line))


def split_entry_lines(text):
    entries = []
    current = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if is_section_or_noise(line):
            continue
        if ENTRY_START_RE.match(line) and (POS_RE.search(line) or NAME_ENTRY_RE.match(line)):
            if current:
                entries.append(" ".join(current))
            current = [line]
        elif current:
            current.append(line)
    if current:
        entries.append(" ".join(current))
    return entries


def split_embedded_entries(raw_entries):
    split_entries = []
    embedded_start = re.compile(rf"\s+(?=\S+[{PITCH}](?:\s*-\s*[{PITCH}])?\s+(?:[\[［]|[^七八九]*[(（]))")
    for entry in raw_entries:
        parts = embedded_start.split(entry)
        if len(parts) == 1:
            split_entries.append(entry)
            continue
        buffer = ""
        for part in parts:
            candidate = normalize_space(part)
            if not candidate:
                continue
            if buffer:
                combined = normalize_space(f"{buffer} {candidate}")
                if LESSON_RE.search(buffer) and (POS_RE.search(candidate) or NAME_ENTRY_RE.match(candidate)):
                    split_entries.append(buffer)
                    buffer = candidate
                else:
                    buffer = combined
            else:
                buffer = candidate
        if buffer:
            split_entries.append(buffer)
    return split_entries


def parse_entry(raw_entry):
    raw = normalize_space(raw_entry)
    start = ENTRY_START_RE.match(raw)
    if not start:
        return None
    star = bool(start.group("star"))
    word = start.group("word")
    pitch = start.group("pitch") or ""
    rest = raw[start.end() :].strip()

    kanji = ""
    kanji_match = KANJI_RE.search(rest)
    if kanji_match and kanji_match.start() < 40:
        kanji = normalize_space(kanji_match.group("kanji"))
        rest = normalize_space(rest[kanji_match.end() :])

    pos_match = POS_RE.search(rest)
    if not pos_match:
        name_match = NAME_ENTRY_RE.match(raw)
        if name_match:
            lesson, _ = normalize_lesson(name_match.group("lesson"))
            return {
                "starred": bool(name_match.group("star")),
                "word": name_match.group("word"),
                "pitch": normalize_space(name_match.group("pitch") or ""),
                "kanji": normalize_space(name_match.group("kanji")),
                "part_of_speech": "名",
                "meaning": normalize_space(name_match.group("meaning")),
                "lesson_source": lesson,
                "raw_entry": raw,
            }
        return None
    pos = normalize_space(pos_match.group("pos"))
    pre_pos_meaning = normalize_space(rest[: pos_match.start()])
    meaning_lesson = normalize_space(f"{pre_pos_meaning} {rest[pos_match.end() :]}")
    lesson, meaning = normalize_lesson(meaning_lesson)
    if not lesson:
        return None
    meaning = meaning.replace(" ;", ";").replace("； ", "；")
    meaning = meaning.replace("， ", "，")
    return {
        "starred": star,
        "word": word,
        "pitch": pitch,
        "kanji": kanji,
        "part_of_speech": pos,
        "meaning": meaning,
        "lesson_source": lesson,
        "raw_entry": raw,
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Parse PEP Japanese 7-9 vocabulary from SmartEdu PDF text.")
    parser.add_argument(
        "--input",
        default="anki-jp/sources/rj_jp_g9_full_2019/text/pep_japanese_g9_full_2019_smartedu_assets_document.txt",
    )
    parser.add_argument(
        "--output-tsv",
        default="anki-jp/sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_from_pdf_text.tsv",
    )
    parser.add_argument(
        "--output-json",
        default="anki-jp/sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_from_pdf_text.json",
    )
    parser.add_argument(
        "--raw-output",
        default="anki-jp/sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_raw_entries.txt",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    text = Path(args.input).read_text(encoding="utf-8")
    vocab_text = extract_vocab_text(text)
    raw_entries = split_embedded_entries(split_entry_lines(vocab_text))
    entries = []
    failures = []
    for raw in raw_entries:
        entry = parse_entry(raw)
        if entry:
            entry["entry_index"] = len(entries) + 1
            entries.append(entry)
        else:
            failures.append(raw)

    output_tsv = Path(args.output_tsv)
    output_tsv.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "entry_index",
        "starred",
        "word",
        "pitch",
        "kanji",
        "part_of_speech",
        "meaning",
        "lesson_source",
        "raw_entry",
    ]
    with output_tsv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(entries)

    payload = {
        "source": "SmartEdu official PDF text extraction",
        "sourcePdf": "anki-jp/sources/rj_jp_g9_full_2019/pdf/pep_japanese_g9_full_2019_smartedu_assets_document.pdf",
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
