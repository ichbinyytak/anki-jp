# Anki JP

人教版日语七至九年级词汇的 Anki 牌组生成项目。

当前牌组基于 SmartEdu 官方 PDF 的可提取文本层生成，共 1383 个词条。生成出的 Anki 卡片支持 Anki 内置日语 TTS：

```text
[anki:tts lang=ja_JP]
```

## Download

成品文件不提交到 Git 仓库，放在 GitHub Release 里。

Release asset:

- `pep_g7_g9_full_outputs.zip`

压缩包内包含：

- `outputs/pep_g7_g9_full/pep_g7_g9_full.apkg`
- `outputs/pep_g7_g9_full/pep_g7_g9_full.json`
- `outputs/pep_g7_g9_full/pep_g7_g9_full.md`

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

Main cleaned source files:

- `sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaned.json`
- `sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaned.tsv`
- `sources/rj_jp_g9_full_2019/extracted/pep_g7_g9_vocab_cleaning_report.json`

Current source status:

- 1383 entries.
- 0 parse failures.
- 0 blank words.
- 0 blank meanings.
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
```

Build full Anki JSON:

```bash
python3 scripts/build_pep_g7_g9_anki_json.py
```

Generate Markdown preview:

```bash
python3 scripts/generate_japanese_text.py --input outputs/pep_g7_g9_full/pep_g7_g9_full.json
```

Generate Anki deck:

```bash
python3 scripts/generate_japanese_deck.py --input outputs/pep_g7_g9_full/pep_g7_g9_full.json
```

## Release

The repository ignores `outputs/` and `releases/`.

To create the release zip locally:

```bash
mkdir -p releases
zip -r releases/pep_g7_g9_full_outputs.zip outputs
```

To publish on GitHub:

1. Push the repository to GitHub.
2. Open the GitHub repository page.
3. Go to **Releases**.
4. Click **Draft a new release**.
5. Create a tag, for example `v0.1.0`.
6. Set the release title, for example `PEP Japanese 7-9 Vocabulary Deck v0.1.0`.
7. Upload `releases/pep_g7_g9_full_outputs.zip` as the release asset.
8. Publish the release.

## Notes

Examples are a safe draft set. Selected common entries have natural examples; the rest use conservative study/word-making examples so every card is importable and reviewable. Improve examples over time in `outputs/pep_g7_g9_full/pep_g7_g9_full.json`, then regenerate the deck.
