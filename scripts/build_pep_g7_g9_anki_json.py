#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path


SPECIAL_EXAMPLES_BY_INDEX = {
    1: ("あ、雨が降っています。", "啊，正在下雨。"),
    2: ("ああ、分かりました。", "哦，我明白了。"),
    4: ("家族への愛は大切です。", "对家人的爱很重要。"),
    5: ("朝、先生に挨拶します。", "早上向老师问好。"),
    6: ("暑い日にアイスクリームを食べます。", "热天吃冰激凌。"),
    7: ("休みの間、毎日日本語を勉強しました。", "假期期间，我每天学习日语。"),
    8: ("相手の話をよく聞きます。", "认真听对方说话。"),
    9: ("明日、友達に会います。", "明天见朋友。"),
    10: ("この靴は足に合います。", "这双鞋合脚。"),
    11: ("空の青がきれいです。", "天空的蓝色很漂亮。"),
    12: ("青いかばんを買いました。", "我买了一个蓝色的包。"),
}

SPECIAL_EXAMPLES = {
    "あ": ("あ、雨が降っています。", "啊，正在下雨。"),
    "あい": ("家族への愛は大切です。", "对家人的爱很重要。"),
    "あいさつ": ("朝、先生に挨拶します。", "早上向老师问好。"),
    "アイスクリーム": ("暑い日にアイスクリームを食べます。", "热天吃冰激凌。"),
    "あいだ": ("休みの間、毎日日本語を勉強しました。", "假期期间，我每天学习日语。"),
    "あいて": ("相手の話をよく聞きます。", "认真听对方说话。"),
    "あう|会う": ("明日、友達に会います。", "明天见朋友。"),
    "あう|合う": ("この靴は足に合います。", "这双鞋合脚。"),
    "あお": ("空の青がきれいです。", "天空的蓝色很漂亮。"),
    "あおい": ("青いかばんを買いました。", "我买了一个蓝色的包。"),
    "いいえ": ("いいえ、違います。", "不，不是。"),
    "はい": ("はい、分かりました。", "是，我明白了。"),
    "する": ("宿題をします。", "做作业。"),
    "くる": ("明日、友達が来ます。", "明天朋友会来。"),
}

NAME_POS = {
    "人名",
    "地名",
    "国名",
    "站名",
    "寺名",
    "鸟名",
    "浴池名",
    "书名",
    "狗名",
    "餐厅名",
    "猫名",
    "学校名",
    "机器人名",
    "建筑名",
}


def normalize_text(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def display_word(entry):
    return entry.get("anki_kanji") or entry.get("kanji") or entry["word"]


def special_key(entry):
    return f"{entry['word']}|{entry.get('kanji', '')}"


def has_pos(entry, needle):
    return needle in entry.get("part_of_speech_raw", "") or needle in entry.get("part_of_speech", "")


def topic_particle(term):
    if term.endswith(("ん", "ン")):
        return "は"
    return "は"


def first_meaning(meaning):
    text = normalize_text(meaning)
    text = re.sub(r"^[（(][^）)]*[）)]", "", text).strip()
    first = re.split(r"[，；、;]", text)[0].strip()
    return first or text or "这个词"


def masu_form(term, pos_raw):
    if term == "来る":
        return "来ます"
    if term == "する":
        return "します"
    if "动3" in pos_raw:
        return f"{term}します"
    if "动2" in pos_raw and term.endswith("る"):
        return f"{term[:-1]}ます"
    if "动1" in pos_raw:
        endings = {
            "う": "います",
            "く": "きます",
            "ぐ": "ぎます",
            "す": "します",
            "つ": "ちます",
            "ぬ": "にます",
            "ぶ": "びます",
            "む": "みます",
            "る": "ります",
        }
        for ending, replacement in endings.items():
            if term.endswith(ending):
                return f"{term[:-1]}{replacement}"
    return term


def build_example(entry):
    if entry["entry_index"] in SPECIAL_EXAMPLES_BY_INDEX:
        return SPECIAL_EXAMPLES_BY_INDEX[entry["entry_index"]]

    key = special_key(entry)
    if key in SPECIAL_EXAMPLES:
        return SPECIAL_EXAMPLES[key]
    if entry["word"] in SPECIAL_EXAMPLES:
        return SPECIAL_EXAMPLES[entry["word"]]

    term = display_word(entry)
    word = entry["word"]
    meaning = entry["meaning"]
    pos_raw = entry.get("part_of_speech_raw", "")
    pos = entry.get("part_of_speech", "")

    if pos_raw in NAME_POS or pos in NAME_POS:
        return f"{term}について調べました。", f"我查了关于{meaning}的资料。"

    if "叹词" in pos:
        return f"{word}、そうですか。", f"{meaning}，是这样啊。"

    if "连词" in pos:
        return f"{word}、次の文を読みます。", f"{meaning}，接着读下一句。"

    if "名词" in pos and "动" not in pos_raw and "形" not in pos_raw:
        return f"{term}について勉強します。", f"学习关于{first_meaning(meaning)}的内容。"

    clean = term.replace("～", "")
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
        "isRelatedWord": bool(entry.get("is_related_word")),
        "starred": bool(entry.get("starred")),
        "sourceEntryIndex": entry["entry_index"],
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Build full Anki JSON from the cleaned PEP Japanese 7-9 vocabulary.")
    parser.add_argument(
        "--input",
        default="anki-jp/sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaned.json",
    )
    parser.add_argument(
        "--output",
        default="anki-jp/outputs/pep_g7_g9_full/pep_g7_g9_full.json",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    source = json.loads(Path(args.input).read_text(encoding="utf-8"))
    entries = source["entries"]
    words = [convert_entry(entry) for entry in entries]
    payload = {
        "deckName": "人教版日语七至九年级词汇 Full 1383 TTS",
        "modelName": "人教版日语七至九年级词汇 TTS Model v3",
        "source": args.input,
        "wordCount": len(words),
        "notes": [
            "Generated from the cleaned SmartEdu official PDF text source.",
            "Examples are generated draft sentences and should be reviewed over time.",
        ],
        "words": words,
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{output} generated with {len(words)} words.")


if __name__ == "__main__":
    main()
