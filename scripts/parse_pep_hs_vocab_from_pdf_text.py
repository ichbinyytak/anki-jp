#!/usr/bin/env python3
import argparse
import csv
import json
import re
from pathlib import Path


PITCH = "⓪①②③④⑤⑥⑦⑧⑨"
PITCH_RE = rf"[{PITCH}]+(?:\s*[-－+]\s*[{PITCH}]+)*"
KANJI_RE = re.compile(r"[\[［]\s*(?P<kanji>.+?)\s*[\]］]")
POS_RE = re.compile(r"[（(]\s*(?P<pos>[^()（）]+?)\s*[）)]")
LESSON_RE = re.compile(r"(?P<lesson>\d{1,2})\s*$")
ENTRY_START_RE = re.compile(rf"^\s*(?P<marker>[*☆])?\s*(?P<word>\S+)(?:\s+(?P<pitch>{PITCH_RE}))?\s+")
WORD_FRAGMENT_RE = re.compile(r"^[*☆]?\s*[\u3040-\u30ffー・]+(?:\s+[\u3040-\u30ffー・]+)?\s*$")


def normalize_space(text):
    return re.sub(r"\s+", " ", (text or "").replace("\f", " ")).strip()


def extract_vocab_text(full_text):
    start_match = re.search(r"词\s+汇\s+表\s+说明：1\.\s*\*", full_text)
    if not start_match:
        start_match = re.search(r"说明：1\.\s*\*\s*表示《普通高中日语课程标准", full_text)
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
    if text.startswith("付録") or text.startswith("附录"):
        return True
    if re.fullmatch(r"[あ-んア-ンー]", text):
        return True
    if re.fullmatch(r"\d+\s+日语\s+.*", text):
        return True
    if re.fullmatch(r"(付録\s*)?\d+", text):
        return True
    return False


def looks_like_entry_start(line):
    return bool(ENTRY_START_RE.match(line)) and (
        re.search(PITCH_RE, line)
        or "[" in line
        or "［" in line
        or "(" in line
        or "（" in line
        or line.lstrip().startswith("☆")
    )


def split_entry_lines(vocab_text):
    entries = []
    pending = ""
    prefix_fragment = ""
    proper_names = False
    for raw in vocab_text.splitlines():
        line = normalize_space(raw)
        if not line:
            continue
        if line == "专有名词":
            proper_names = True
            continue
        if is_noise(line):
            continue

        if WORD_FRAGMENT_RE.fullmatch(line) and not looks_like_entry_start(line):
            if pending and LESSON_RE.search(pending):
                entries.append((pending, proper_names))
                pending = ""
                prefix_fragment = normalize_space(prefix_fragment + line)
            elif not pending:
                prefix_fragment = normalize_space(prefix_fragment + line)
            else:
                pending = normalize_space(pending + " " + line)
            continue

        if looks_like_entry_start(line):
            if pending:
                entries.append((pending, proper_names))
                pending = ""
            if prefix_fragment:
                line = normalize_space(line.replace("☆", f"☆ {prefix_fragment}", 1))
                prefix_fragment = ""
            pending = line
        elif pending:
            pending = normalize_space(pending + " " + line)
        else:
            entries.append((line, proper_names))

        if pending and LESSON_RE.search(pending):
            # Keep proper-name rows open for one possible following kana-only suffix line.
            if pending.lstrip().startswith("☆"):
                continue
            entries.append((pending, proper_names))
            pending = ""

    if pending:
        entries.append((pending, proper_names))
    return entries


def apply_text_layer_fixups(raw_entries, book_title):
    replacements = {
        "* いくせい ⓪ [ 育成 ] ( 名·动 3 他 ) 培养": "* いくせい ⓪ [ 育成 ] ( 名·动 3 他 ) 培养 11",
        "かくかぞく ③ [ 核家族 ] (名) 3": "かくかぞく ③ [ 核家族 ] (名) （父母与未婚子女构成的）小家庭 3",
        "* たつ ① [ 経つ ] (动1自) 过；": "* たつ ① [ 経つ ] (动1自) 过；（时间）流逝 6",
        "* かけこみじょうしゃ ⑤ (名) 赶在车门关闭前冲上车 11": "* かけこみじょうしゃ ⑤ [ 駆け込み乗車 ] (名) 赶在车门关闭前冲上车 11",
    }
    skip_exact = {
        "（父母与未婚子女构成的）",
        "小家庭",
        "（时间）流逝 6",
        "[ 駆け込み",
        "乗車 ]",
        "じんるいうんめい [ 人類運命",
        "きょうどうたい 共同体 ]",
    }
    skip_contains = {
        "しゃんはいびじゅつえいがせいさ",
        "こくりつとんこうげいじゅ",
        "つけんきゅうしょ",
        "☆ ① - ⓪ - ③ [ 上海美術映画製作所 ]",
        "☆ ⓪ - ① - ⓪ [ 国立敦煌芸術研究所 ]",
        "* ①+⓪ (名) 人类命运共同体",
    }
    additions = []
    if "必修第三册" in book_title:
        additions.append(("☆ しゃんはいびじゅつえいがせいさくじょ ① - ⓪ - ③ [ 上海美術映画製作所 ] 上海美术电影制片厂 11", True))
    if "选择性必修第一册" in book_title:
        additions.append(("☆ こくりつとんこうげいじゅつけんきゅうしょ ⓪ - ① - ⓪ [ 国立敦煌芸術研究所 ] 国立敦煌艺术研究所 6", True))
    if "选择性必修第二册" in book_title:
        additions.append(("* じんるいうんめいきょうどうたい ①+⓪ [ 人類運命共同体 ] (名) 人类命运共同体 16", False))

    fixed = []
    for raw, proper_names in raw_entries:
        raw = normalize_space(raw)
        if raw in skip_exact:
            continue
        if any(piece in raw for piece in skip_contains):
            continue
        fixed.append((replacements.get(raw, raw), proper_names))
    fixed.extend(additions)
    return fixed


def parse_entry(raw_entry, proper_names=False):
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

    if (marker == "☆" or proper_names) and not pos:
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
    parser = argparse.ArgumentParser(description="Parse PEP high-school Japanese vocabulary from PDF text.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--source-pdf", required=True)
    parser.add_argument("--book-title", required=True)
    parser.add_argument("--output-tsv", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--raw-output", required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    text = Path(args.input).read_text(encoding="utf-8")
    vocab_text = extract_vocab_text(text)
    raw_entries = apply_text_layer_fixups(split_entry_lines(vocab_text), args.book_title)
    entries = []
    failures = []
    for raw, proper_names in raw_entries:
        entry = parse_entry(raw, proper_names)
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
        "bookTitle": args.book_title,
        "sourcePdf": args.source_pdf,
        "entryCount": len(entries),
        "parseFailureCount": len(failures),
        "entries": entries,
        "failures": failures,
    }
    Path(args.output_json).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path(args.raw_output).write_text("\n".join(raw for raw, _ in raw_entries) + "\n", encoding="utf-8")
    print(f"Wrote {output_tsv} with {len(entries)} entries.")
    print(f"Wrote {args.output_json}; failures: {len(failures)}.")
    print(f"Wrote {args.raw_output} with {len(raw_entries)} raw entries.")
    if failures:
        print("First failures:")
        for failure in failures[:10]:
            print(failure)


if __name__ == "__main__":
    main()
