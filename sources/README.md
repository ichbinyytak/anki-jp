# Japanese Textbook Vocabulary Sources

## Working Rule

Before extracting or generating vocabulary files, first choose the fastest reliable method:

1. Search for an official or highly structured text source.
2. Save original sources locally before extraction.
3. Extract into an intermediate checked word list before creating Anki JSON.
4. Verify completeness by row counts, duplicates, parse failures, and spot checks against the source.

## Current Sources

Use only the SmartEdu official PDF text extraction for this project.

### 七至九年级总词表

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

### 高一必修第一册

- SmartEdu CDN PDF, assets_document:
  `https://cdncs.ykt.cbern.com.cn/v0.1/static/edu_product/esp/assets_document/c71014f5-3bf1-47e2-b9db-d70b79f2b33d.pkg/pdf.pdf`
- SmartEdu CDN PDF, assets:
  `https://cdncs.ykt.cbern.com.cn/v0.1/static/edu_product/esp/assets/c71014f5-3bf1-47e2-b9db-d70b79f2b33d.pkg/pdf.pdf`
- Local PDFs:
  - `rj_jp_hs_b1/pdf/pep_japanese_hs_b1_smartedu_assets_document.pdf`
  - `rj_jp_hs_b1/pdf/pep_japanese_hs_b1_smartedu_assets.pdf`
- Extracted text:
  - `rj_jp_hs_b1/text/pep_japanese_hs_b1_smartedu_assets_document.txt`
  - `rj_jp_hs_b1/text/pep_japanese_hs_b1_smartedu_assets.txt`

### 高中后续教材

Use the same official CDN route:

`https://cdncs.ykt.cbern.com.cn/v0.1/static/edu_product/esp/assets_document/{content-id}.pkg/pdf.pdf`

`https://cdncs.ykt.cbern.com.cn/v0.1/static/edu_product/esp/assets/{content-id}.pkg/pdf.pdf`

Official SmartEdu content ids:

- 必修第二册: `4e1aa546-1a1c-4ec5-81be-7c293ea0f1cf`
- 必修第三册: `c0bdc3f4-f189-4491-8f0a-2bdc1a067be7`
- 选择性必修第一册: `f63149dd-0d2b-462f-b23d-fa6f9ec68b55`
- 选择性必修第二册: `2c9f3a96-3ece-49f7-a2c4-b389337a1deb`

Local source directories:

- `rj_jp_hs_b2/`
- `rj_jp_hs_b3/`
- `rj_jp_hs_xb1/`
- `rj_jp_hs_xb2/`

## Vocabulary Files

### 七至九年级总词表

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

Parse/clean result:

- 1383 entries.
- 0 parse failures.
- 0 blank words.
- 0 blank meanings.
- 312 blank kanji/spelling fields; `anki_kanji` falls back to `word` for these.
- Only duplicate warning: `ベル` in `八-10`, where one row is the noun `铃` and one row is the person name `贝尔`. Keep both.

### 高一必修第一册

- Parser:
  `../scripts/parse_pep_hs_b1_vocab_from_pdf_text.py`
- Cleaner:
  `../scripts/clean_pep_hs_b1_vocab.py`
- Parsed source:
  - `rj_jp_hs_b1/extracted/pep_hs_b1_vocab_from_pdf_text.tsv`
  - `rj_jp_hs_b1/extracted/pep_hs_b1_vocab_from_pdf_text.json`
  - `rj_jp_hs_b1/extracted/pep_hs_b1_vocab_raw_entries.txt`
- Cleaned source:
  - `rj_jp_hs_b1/extracted/pep_hs_b1_vocab_cleaned.tsv`
  - `rj_jp_hs_b1/extracted/pep_hs_b1_vocab_cleaned.json`
  - `rj_jp_hs_b1/extracted/pep_hs_b1_vocab_cleaning_report.json`

Parse/clean result:

- 319 entries.
- 0 parse failures.
- 0 blank words.
- 0 blank meanings.
- 2 blank pitch fields; both are source suffix entries without pitch marks: `けい [～系]`, `しゃ [～者]`.
- 61 blank kanji/spelling fields; `anki_kanji` falls back to `word` for these.
- 0 quality issue rows.

### 高中后续教材

- Parser: `../scripts/parse_pep_hs_vocab_from_pdf_text.py`
- Cleaner: `../scripts/clean_pep_hs_vocab.py`
- Builder: `../scripts/build_pep_hs_anki_json.py`

Parse/clean result:

- 必修第二册: 333 entries, 0 parse failures, 0 quality issue rows.
- 必修第三册: 331 entries, 0 parse failures, 0 quality issue rows.
- 选择性必修第一册: 598 entries, 0 parse failures, 0 quality issue rows.
- 选择性必修第二册: 531 entries, 0 parse failures, 0 quality issue rows.

Text-layer fixups preserved in the parser:

- 必修第三册: restored `いくせい` lesson and `しゃんはいびじゅつえいがせいさくじょ`.
- 选择性必修第一册: restored split meanings for `かくかぞく`, `たつ`, and `こくりつとんこうげいじゅつけんきゅうしょ`.
- 选择性必修第二册: restored split kanji for `かけこみじょうしゃ` and `じんるいうんめいきょうどうたい`.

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
- Builder: `../scripts/build_pep_hs_b1_anki_json.py`
- `../outputs/pep_hs_b1_full/pep_hs_b1_full.json`
- `../outputs/pep_hs_b1_full/pep_hs_b1_full.md`
- `../outputs/pep_hs_b1_full/pep_hs_b1_full.apkg`
- `../outputs/pep_hs_b1_full/source_pdf/pep_japanese_hs_b1_smartedu_assets.pdf`
- `../outputs/pep_hs_b1_full/source_pdf/pep_japanese_hs_b1_smartedu_assets_document.pdf`

Full output status:

- 1383 words.
- 1383 Anki notes/cards.
- 319 high-school 必修第一册 words.
- 319 high-school 必修第一册 Anki notes/cards.
- 333 high-school 必修第二册 words/cards.
- 331 high-school 必修第三册 words/cards.
- 598 high-school 选择性必修第一册 words/cards.
- 531 high-school 选择性必修第二册 words/cards.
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

`../outputs/pep_hs_b1_full/pep_hs_b1_full.json`

`../outputs/pep_hs_b2_full/pep_hs_b2_full.json`

`../outputs/pep_hs_b3_full/pep_hs_b3_full.json`

`../outputs/pep_hs_xb1_full/pep_hs_xb1_full.json`

`../outputs/pep_hs_xb2_full/pep_hs_xb2_full.json`

Keep preserving `pitch`, `sourceMeaning`, and `lessonSource` from the cleaned source.
