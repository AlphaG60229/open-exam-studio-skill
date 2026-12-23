# Open Exam Studio | AI question-writing Skill

[繁體中文](README.md) ｜ **English**

Finished every past paper? Give your notes or an exam topic to an AI and get a source-cited question bank you can practise offline.

Free, any subject, no sign-up. Your answers stay in your browser.

> The quiz app's interface and demo questions are in Traditional Chinese for now. Questions can be written in any language. Help with an English interface is welcome.

## Get started

1. **Download** `open-exam-studio-skill.zip` from [Releases](../../releases/latest). No need to unzip it.
2. **Drop it into your AI chat** and say "Use this to write questions for me."
3. **Pick a starting point:** attach your own notes, or just name a topic.

**Your AI won't take a ZIP?** Unzip it and send only `SKILL.md`. It holds all the rules and the format needed to write questions.

The AI gives you a web page file to open and practise with. If it can only reply with text, save the question bank as a `.json` file, open `index.html` from the ZIP, and import the bank with the 題庫 (question bank) button at the top right.

> A Skill is an instruction manual for the AI. This one covers how to write questions, how to cite sources, and what to do when no source can be found. Any AI that can read attachments is worth trying, though results vary by platform.

## What the quiz app does

- Single choice, multiple choice, true/false, calculation and essay questions
- Mock exams, review of wrong answers, and a topic mind map
- A source for every question, with before-and-after text for amended laws
- Three visual styles, on phone and desktop
- Export to a single file you can share

To look around first, download `index.html` and open it. It includes six demo questions on occupational safety and health in Taiwan.

## Before you rely on it

- **Questions are written by AI, so check them.** The "official source" label is set by whoever made the bank. The validator does not compare quotes with the original text.
- **Essay scores only match keywords.** They do not understand meaning and are for self-review.
- **Progress does not sync by itself.** Clearing browser data erases it. Use a sync code to move to another device.
- **Files you upload to an AI** are handled under that platform's terms. The quiz app itself sends nothing.

## For developers

| Path | Purpose |
|---|---|
| `SKILL.md` | Instructions for the AI |
| `index.html` | Quiz app with the demo bank |
| `schema.json` | Question bank format |
| `profiles/` | Official domains each field may cite |
| `examples/` | Sample handout and the bank made from it |
| `scripts/validate_bank.py` | Checks banks and HTML (Python 3 only) |
| `scripts/build_skill.py` | Builds the small ZIP for AI chats (10 files or fewer) |
| `scripts/build_artifact.py` | Builds the Claude Artifact version, where Claude can grade essays in one click |
| `tests/` | Automated tests |

```
python3 scripts/validate_bank.py bank.json
pip install playwright jsonschema && playwright install chromium
python3 -m unittest discover -s tests
```

The Artifact version needs the `sample` and `downloads` capabilities. Grading uses the viewer's own Claude allowance.

To host it, turn on GitHub Pages. Pushing a `v*` tag creates a Release.

Found a mistake? Open an issue with the correction template and link the official source. To support another exam, add a source profile modelled on `profiles/tw-ehs.json`.

## License

[MIT](LICENSE). Use, change and share it freely; keep the license notice.
