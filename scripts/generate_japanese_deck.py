#!/usr/bin/env python3
import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import genanki


FIELDS = [
    "word",
    "kanji",
    "partOfSpeech",
    "example",
    "translation",
]

OPTIONAL_FIELDS = [
    "pitch",
    "sourceMeaning",
    "lessonSource",
    "isRelatedWord",
    "starred",
]


CARD_CSS = """
.card {
    font-family: "Hiragino Sans", "Yu Gothic", "Noto Sans CJK JP", "Helvetica Neue", Arial, sans-serif;
    font-size: 18px;
    text-align: center;
    color: #263238;
    background-color: #f5f5f2;
}
.front, .back {
    background-color: #ffffff;
    padding: 28px 30px;
    border-radius: 8px;
    box-shadow: 0 4px 10px rgba(38, 50, 56, 0.12);
}
.word {
    position: relative;
    display: inline-block;
    font-size: 44px;
    font-weight: 700;
    color: #243443;
    line-height: 1.15;
    margin-bottom: 10px;
}
.pitch {
    position: absolute;
    top: -0.55em;
    right: -1.15em;
    font-size: 16px;
    font-weight: 500;
    color: #8a6d3b;
    line-height: 1;
}
.kanji {
    font-size: 30px;
    font-weight: 600;
    color: #8a2f2a;
    line-height: 1.25;
    margin-bottom: 8px;
}
.pos {
    font-size: 12px;
    color: #7f8c8d;
    margin-bottom: 16px;
}
.example {
    font-size: 20px;
    color: #34495e;
    line-height: 1.55;
    margin: 12px 0 8px;
    padding: 13px 15px;
    background-color: #eef1f3;
    border-radius: 8px;
}
.translation {
    font-size: 23px;
    font-weight: 600;
    color: #24805e;
    line-height: 1.45;
    margin: 12px 0 6px;
}
.source-meaning {
    font-size: 29px;
    font-weight: 650;
    color: #c0392b;
    line-height: 1.45;
    margin: 12px 0;
}
.lesson-source {
    font-size: 11px;
    color: #95a5a6;
    margin-top: 10px;
    text-align: right;
}
.tts {
    margin-top: 14px;
    font-size: 13px;
    color: #95a5a6;
}
"""


def stable_id(value):
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % 2_000_000_000 + 1


def slugify(value):
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower()).strip("_")
    return slug or "japanese_vocabulary"


def load_payload(input_path):
    if input_path == "-":
        raw = sys.stdin.read()
    else:
        raw = Path(input_path).read_text(encoding="utf-8")
    payload = json.loads(raw)
    if isinstance(payload, list):
        return {}, payload
    if isinstance(payload, dict) and isinstance(payload.get("words"), list):
        return payload, payload["words"]
    raise ValueError("Input must be a JSON array or an object with a words array.")


def validate_words(words):
    if not words:
        raise ValueError("words must not be empty.")

    seen = {}
    errors = []
    for index, word in enumerate(words, start=1):
        if not isinstance(word, dict):
            errors.append(f"#{index}: item must be an object")
            continue

        missing = [field for field in FIELDS if field not in word]
        if missing:
            errors.append(f"#{index}: missing fields: {', '.join(missing)}")
            continue

        empty = [field for field in FIELDS if not str(word[field]).strip()]
        if empty:
            errors.append(f"#{index} {word.get('word', '')}: empty fields: {', '.join(empty)}")

        key = "\t".join(str(word.get(field, "")).strip() for field in FIELDS + ["sourceMeaning", "lessonSource"])
        if key in seen:
            errors.append(f"#{index} {word['word']}: duplicate of #{seen[key]}")
        else:
            seen[key] = index

    if errors:
        raise ValueError("\n".join(errors))


def create_model(model_name, model_id):
    return genanki.Model(
        model_id,
        model_name,
        fields=[
            {"name": "Word"},
            {"name": "Kanji"},
            {"name": "PartOfSpeech"},
            {"name": "Example"},
            {"name": "Translation"},
            {"name": "Pitch"},
            {"name": "SourceMeaning"},
            {"name": "LessonSource"},
            {"name": "IsRelatedWord"},
            {"name": "Starred"},
        ],
        templates=[
            {
                "name": "Japanese Dictionary Card",
                "qfmt": """
<div class="front">
    <div class="word">{{Word}}</div>
    <div class="example">{{Example}}</div>
    <div class="tts">[anki:tts lang=ja_JP]{{Word}}。{{Example}}[/anki:tts]</div>
</div>
""",
                "afmt": """
<div class="back">
    <div class="word">{{Word}}{{#Pitch}}<span class="pitch">{{Pitch}}</span>{{/Pitch}}</div>
    <div class="kanji">{{Kanji}}</div>
    <div class="pos">{{PartOfSpeech}}</div>
    <div class="source-meaning">{{SourceMeaning}}</div>
    <div class="example">{{Example}}</div>
    <div class="translation">{{Translation}}</div>
    <div class="lesson-source">{{LessonSource}}</div>
    <div class="tts">[anki:tts lang=ja_JP]{{Word}}。{{Example}}[/anki:tts]</div>
</div>
""",
            }
        ],
        css=CARD_CSS,
    )


def build_deck(words, deck_name, model_name):
    deck_id = stable_id(f"deck:{deck_name}")
    model_id = stable_id(f"model:{model_name}")
    model = create_model(model_name, model_id)
    deck = genanki.Deck(deck_id, deck_name)

    for word in words:
        word_key = "\t".join(str(word.get(field, "")).strip() for field in FIELDS + ["sourceMeaning", "lessonSource"])
        note = genanki.Note(
            model=model,
            fields=[
                html.escape(str(word["word"]).strip()),
                html.escape(str(word["kanji"]).strip()),
                html.escape(str(word["partOfSpeech"]).strip()),
                html.escape(str(word["example"]).strip()),
                html.escape(str(word["translation"]).strip()),
                html.escape(str(word.get("pitch", "")).strip()),
                html.escape(str(word.get("sourceMeaning", "")).strip()),
                html.escape(str(word.get("lessonSource", "")).strip()),
                html.escape("是" if word.get("isRelatedWord") is True else str(word.get("isRelatedWord", "")).strip()),
                html.escape("是" if word.get("starred") is True else str(word.get("starred", "")).strip()),
            ],
            guid=genanki.guid_for(deck_name, word_key),
        )
        deck.add_note(note)

    return deck


def parse_args():
    parser = argparse.ArgumentParser(description="Generate a Japanese Anki dictionary deck from JSON.")
    parser.add_argument("--input", required=True, help="JSON file path, or '-' for stdin.")
    parser.add_argument("--deck-name", help="Anki deck name. Overrides deckName in JSON.")
    parser.add_argument("--model-name", help="Anki note model name.")
    parser.add_argument("--output", help="Output .apkg path.")
    return parser.parse_args()


def main():
    args = parse_args()
    meta, words = load_payload(args.input)
    deck_name = args.deck_name or meta.get("deckName") or "Japanese Vocabulary"
    model_name = args.model_name or meta.get("modelName") or f"{deck_name} Model"
    output = args.output or meta.get("output")
    if not output:
        output = str(Path(slugify(deck_name)).with_suffix(".apkg")) if args.input == "-" else str(Path(args.input).with_suffix(".apkg"))

    validate_words(words)

    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    package = genanki.Package(build_deck(words, deck_name, model_name))
    package.write_to_file(str(output_path))
    print(f"{output_path} generated with {len(words)} words.")


if __name__ == "__main__":
    main()
