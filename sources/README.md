# Japanese Textbook Vocabulary Sources

## Working Rule

Before extracting or generating vocabulary files, first choose the fastest reliable method:

1. Search for an official or highly structured text source.
2. Save original sources locally before extraction.
3. Extract into an intermediate checked word list before creating Anki JSON.
4. Verify completeness by row counts, duplicates, parse failures, and spot checks against the source.

## Current Source

Use only the SmartEdu official PDF text extraction for this project.

- SmartEdu CDN PDF, assets_document:
  `https://cdncs.ykt.cbern.com.cn/v0.1/static/edu_product/esp/assets_document/1021e4bc-163f-4d8a-ae00-465aeaa75825.pkg/pdf.pdf`
- SmartEdu CDN PDF, assets:
  `https://cdncs.ykt.cbern.com.cn/v0.1/static/edu_product/esp/assets/1021e4bc-163f-4d8a-ae00-465aeaa75825.pkg/pdf.pdf`
- Local PDFs:
  - `rj_jp_g9_full_2019/pdf/pep_japanese_g9_full_2019_smartedu_assets_document.pdf`
  - `rj_jp_g9_full_2019/pdf/pep_japanese_g9_full_2019_smartedu_assets.pdf`
- Extracted text:
  - `rj_jp_g9_full_2019/text/pep_japanese_g9_full_2019_smartedu_assets_document.txt`
  - `rj_jp_g9_full_2019/text/pep_japanese_g9_full_2019_smartedu_assets.txt`

## Vocabulary Files

- Parser:
  `../scripts/parse_pep_g7_g9_vocab_from_pdf_text.py`
- Cleaner:
  `../scripts/clean_pep_g7_g9_vocab.py`
- Parsed source:
  - `rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_from_pdf_text.tsv`
  - `rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_from_pdf_text.json`
  - `rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_raw_entries.txt`
- Cleaned source:
  - `rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaned.tsv`
  - `rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaned.json`
  - `rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaning_report.json`

Current parse/clean result:

- 1383 entries.
- 0 parse failures.
- 0 blank words.
- 0 blank meanings.
- 312 blank kanji/spelling fields; `anki_kanji` falls back to `word` for these.
- Only duplicate warning: `ベル` in `八-10`, where one row is the noun `铃` and one row is the person name `贝尔`. Keep both.

Cleaned fields:

- `word`: first-column Japanese word, with source stars removed.
- `pitch`: textbook pitch accent mark.
- `kanji`: textbook Japanese spelling/kanji column.
- `anki_kanji`: `kanji`, or `word` when `kanji` is blank.
- `part_of_speech`: normalized Chinese part-of-speech label.
- `part_of_speech_raw`: source part-of-speech text.
- `meaning`: textbook Chinese meaning.
- `lesson_source`: normalized source such as `九-6`.
- `is_related_word`: whether the original source had `▿`.
- `starred`: whether the original source had a star.
- `raw_entry`: normalized original parsed entry.

## Accepted Anki Template

Full importable output:

- Builder: `../scripts/build_pep_g7_g9_anki_json.py`
- `../outputs/pep_g7_g9_full/pep_g7_g9_full.json`
- `../outputs/pep_g7_g9_full/pep_g7_g9_full.md`
- `../outputs/pep_g7_g9_full/pep_g7_g9_full.apkg`

Full output status:

- 1383 words.
- 1383 Anki notes/cards.
- 0 required blank fields.
- Examples are a safe draft set: selected common entries have natural examples; the rest use conservative study/word-making examples so every card is importable and reviewable.

Front:

1. Japanese word.
2. Japanese example sentence.
3. `[anki:tts lang=ja_JP]` reading the word and example.

Back:

1. Japanese word with the textbook pitch mark as a small upper-right mark.
2. Japanese kanji/spelling.
3. Part of speech in small muted text.
4. Textbook Chinese meaning, large and prominent.
5. Japanese example sentence.
6. Chinese example translation, prominent.
7. Lesson source, extra small and right-aligned.
8. `[anki:tts lang=ja_JP]`.

Do not show `starred` or `isRelatedWord` on the card face, though these may remain in JSON for traceability.

Accepted card style:

- Word 44px.
- Pitch 16px, upper-right.
- Kanji 30px.
- Part of speech 12px.
- Textbook meaning 29px.
- Example 20px.
- Example translation 23px.
- Lesson source 11px, right-aligned.

## Next Step

Review and gradually improve the generated examples in:

`../outputs/pep_g7_g9_full/pep_g7_g9_full.json`

Keep preserving `pitch`, `sourceMeaning`, and `lessonSource` from the cleaned source.
