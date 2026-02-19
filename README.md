# export_cursor_chats.py

Exports Cursor agent chat transcripts to readable markdown files.

## What it does

- Reads all `.txt` transcript files from `~/.cursor/projects/<project>/agent-transcripts/`
- Converts each conversation to a formatted `.md` file with user/assistant turns, thinking sections, and tool calls
- Generates an `INDEX.md` listing all exported conversations

## Output

Files are written to `cursor_chat_exports/` in the repo root. Each file is named `YYYYMMDD_HHMMSS_<title>.md`.

## Usage

```bash
python3 cursor_chat_exports/export_cursor_chats.py
```

## Configuration

Edit the constants at the top of the script to change the source project or output directory:

| Constant | Default |
|---|---|
| `CURSOR_PROJECTS_DIR` | `~/.cursor/projects` |
| `PROJECT_NAME` | current project slug |
| `OUTPUT_DIR` | `cursor_chat_exports/` in repo root |
