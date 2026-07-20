# Anki JP

人教版日语词汇的 Anki 牌组生成项目。

当前牌组基于 SmartEdu 官方 PDF 的可提取文本层生成。生成出的 Anki 卡片支持 Anki 内置日语 TTS：

```text
[anki:tts lang=ja_JP]
```

## Download

成品文件不提交到 Git 仓库，放在 GitHub Release 里。

Release asset:

- `pep_g7_g9_full_outputs.zip`
- `pep_hs_b1_full_outputs.zip`
- `pep_hs_b2_full_outputs.zip`
- `pep_hs_b3_full_outputs.zip`
- `pep_hs_xb1_full_outputs.zip`
- `pep_hs_xb2_full_outputs.zip`

`pep_g7_g9_full_outputs.zip` 包含：

- `outputs/pep_g7_g9_full/pep_g7_g9_full.apkg`
- `outputs/pep_g7_g9_full/pep_g7_g9_full.json`
- `outputs/pep_g7_g9_full/pep_g7_g9_full.md`

`pep_hs_b1_full_outputs.zip` 包含：

- `outputs/pep_hs_b1_full/pep_hs_b1_full.apkg`
- `outputs/pep_hs_b1_full/pep_hs_b1_full.json`
- `outputs/pep_hs_b1_full/pep_hs_b1_full.md`
- `outputs/pep_hs_b1_full/source_pdf/pep_japanese_hs_b1_smartedu_assets.pdf`
- `outputs/pep_hs_b1_full/source_pdf/pep_japanese_hs_b1_smartedu_assets_document.pdf`

Other high-school release zips follow the same layout:

- `outputs/pep_hs_b2_full/`
- `outputs/pep_hs_b3_full/`
- `outputs/pep_hs_xb1_full/`
- `outputs/pep_hs_xb2_full/`

Each contains `.apkg`, `.json`, `.md`, and `source_pdf/` with the downloaded SmartEdu PDFs.

导入 Anki 时使用 `.apkg` 文件。

## Card Format

Front:

1. Japanese word.
2. Japanese example sentence.
3. Japanese TTS.

Back:

1. Japanese word with pitch accent in the upper-right.
2. Japanese kanji/spelling.
3. Part of speech.
4. Textbook Chinese meaning.
5. Japanese example sentence.
6. Chinese example translation.
7. Lesson source.
8. Japanese TTS.

## Source

Current source:

- 人教版日语九年级全一册 SmartEdu official PDF text extraction.
- Vocabulary appendix: `七～九年级词汇表`.
- 人教版日语必修第一册 SmartEdu official PDF text extraction.
- 人教版日语必修第二册、必修第三册、选择性必修第一册、选择性必修第二册 SmartEdu official PDF text extraction.
- Vocabulary appendix: `词汇表`.

Main cleaned source files:

- `sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaned.json`
- `sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaned.tsv`
- `sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaning_report.json`
- `sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_cleaned.json`
- `sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_cleaned.tsv`
- `sources/rj_jp_hs_b1/extracted/pep_hs_b1_vocab_cleaning_report.json`
- `sources/rj_jp_hs_b2/extracted/pep_hs_b2_vocab_cleaned.json`
- `sources/rj_jp_hs_b3/extracted/pep_hs_b3_vocab_cleaned.json`
- `sources/rj_jp_hs_xb1/extracted/pep_hs_xb1_vocab_cleaned.json`
- `sources/rj_jp_hs_xb2/extracted/pep_hs_xb2_vocab_cleaned.json`

Current source status:

- 七至九年级: 1383 entries, 0 parse failures, 0 blank words, 0 blank meanings.
- 高一必修第一册: 319 entries, 0 parse failures, 0 blank words, 0 blank meanings.
- 必修第二册: 333 entries, 0 parse failures, 0 quality issues.
- 必修第三册: 331 entries, 0 parse failures, 0 quality issues.
- 选择性必修第一册: 598 entries, 0 parse failures, 0 quality issues.
- 选择性必修第二册: 531 entries, 0 parse failures, 0 quality issues.
- The only duplicate warning is `ベル` in `八-10`; one row is the noun `铃`, one row is the person name `贝尔`, so both are kept.

More source notes are in `sources/README.md`.

## Generate

Install dependency:

```bash
pip install genanki
```

Regenerate cleaned vocabulary from parsed PDF text:

```bash
python3 scripts/clean_pep_g7_g9_vocab.py
python3 scripts/clean_pep_hs_b1_vocab.py
# Remaining high-school books use scripts/clean_pep_hs_vocab.py with arguments.
```

Build full Anki JSON:

```bash
python3 scripts/build_pep_g7_g9_anki_json.py
python3 scripts/build_pep_hs_b1_anki_json.py
# Remaining high-school books use scripts/build_pep_hs_anki_json.py with arguments.
```

Generate Markdown preview:

```bash
python3 scripts/generate_japanese_text.py --input outputs/pep_g7_g9_full/pep_g7_g9_full.json
python3 scripts/generate_japanese_text.py --input outputs/pep_hs_b1_full/pep_hs_b1_full.json
```

Generate Anki deck:

```bash
python3 scripts/generate_japanese_deck.py --input outputs/pep_g7_g9_full/pep_g7_g9_full.json
python3 scripts/generate_japanese_deck.py --input outputs/pep_hs_b1_full/pep_hs_b1_full.json
```

## Release

The repository ignores `outputs/` and `releases/`.

To create the release zip locally:

```bash
mkdir -p releases
zip -r releases/pep_g7_g9_full_outputs.zip outputs/pep_g7_g9_full
zip -r releases/pep_hs_b1_full_outputs.zip outputs/pep_hs_b1_full
zip -r releases/pep_hs_b2_full_outputs.zip outputs/pep_hs_b2_full
zip -r releases/pep_hs_b3_full_outputs.zip outputs/pep_hs_b3_full
zip -r releases/pep_hs_xb1_full_outputs.zip outputs/pep_hs_xb1_full
zip -r releases/pep_hs_xb2_full_outputs.zip outputs/pep_hs_xb2_full
```

To publish on GitHub:

1. Push the repository to GitHub.
2. Open the GitHub repository page.
3. Go to **Releases**.
4. Click **Draft a new release**.
5. Create a tag, for example `v0.2.0`.
6. Set the release title, for example `PEP Japanese Vocabulary Decks v0.2.0`.
7. Upload the desired files from `releases/` as release assets.
8. Publish the release.

## Notes

Examples are a safe draft set. Selected common entries have natural examples; the rest use conservative study/word-making examples so every card is importable and reviewable. Improve examples over time in the output JSON files, then regenerate the deck.
