---
name: japanese-anki-dictionary
description: Use this skill when the user wants to create or update a Japanese vocabulary JSON source and generate human-readable Markdown or an Anki .apkg deck with Japanese ja_JP TTS. The card front shows a Japanese word on the first line and a Japanese example sentence on the second line, and the back shows the Japanese word, Japanese kanji spelling, part of speech, Japanese example sentence, and Chinese translation.
---

# Japanese Anki Dictionary Deck

This skill creates Japanese vocabulary source JSON, a readable Markdown preview, and Anki decks with Japanese-Chinese dictionary cards and built-in Anki Japanese TTS.

## Workflow

1. Collect or create word data with these exact required fields:
   `word`, `kanji`, `partOfSpeech`, `example`, `translation`.
   Textbook-derived decks may also include optional source fields:
   `pitch`, `sourceMeaning`, `lessonSource`, `isRelatedWord`, `starred`.
2. Save the data under a dedicated output folder:

```text
outputs/<deck_slug>/<deck_slug>.json
```

Use either a list of word objects or this object shape:

```json
{
  "deckName": "Japanese Vocabulary",
  "modelName": "Japanese Vocabulary Model",
  "words": [
    {
      "word": "たべる",
      "kanji": "食べる",
      "partOfSpeech": "动词",
      "example": "朝ごはんを食べる。",
      "translation": "吃早饭。",
      "pitch": "②",
      "sourceMeaning": "吃",
      "lessonSource": "七-1"
    }
  ]
}
```

3. Generate the Markdown preview:

```bash
python3 scripts/generate_japanese_text.py --input outputs/japanese_vocabulary/japanese_vocabulary.json
```

4. Generate the Anki deck:

```bash
python3 scripts/generate_japanese_deck.py --input outputs/japanese_vocabulary/japanese_vocabulary.json
```

By default, outputs are written next to the input JSON using the same basename.

## Card Format

Front:

1. Japanese word
2. Japanese example sentence
3. Anki TTS control reading the Japanese word and example with `lang=ja_JP`

Back:

1. Japanese word with textbook pitch accent beside it
2. Japanese kanji spelling
3. Part of speech
4. Textbook Chinese meaning
5. Japanese example sentence
6. Chinese translation of the example sentence
7. Textbook lesson source
8. Anki TTS control reading the Japanese word and example with `lang=ja_JP`

## Current Style

The accepted dictionary-card styling emphasizes the Japanese word and Chinese meaning:

- Word: 44px, dark, bold.
- Pitch accent: 16px, small upper-right mark beside the word.
- Kanji spelling: 30px.
- Part of speech: 12px, subdued helper text.
- Textbook Chinese meaning: 29px, prominent red.
- Japanese example: 20px in a light panel.
- Example Chinese translation: 23px, prominent green.
- Lesson source: 11px, muted and right-aligned.

## Validation

Before finishing, run both generators and confirm they report the expected word count. The scripts reject:

- missing required fields
- empty field values
- duplicate words
- invalid JSON shape

If a user has already imported an earlier deck without TTS, use a new `modelName` or ask them to delete the old note type before reimporting, because Anki may keep the old card template.

## Quality Bar

- Keep `word` useful as the recall prompt. For beginner decks, prefer kana readings such as `たべる`; use `kanji` for the standard kanji form such as `食べる`.
- Keep examples natural, short, and focused on the target word.
- Keep Chinese translations complete and natural.
- Use conventional Chinese part-of-speech labels such as `名词`, `动词`, `形容词`, `副词`, `な形容词`, or `い形容词`.
