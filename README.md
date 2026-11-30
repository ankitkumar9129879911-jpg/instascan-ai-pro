# InstaScan AI Pro

Instagram analytics for authorized Instagram professional accounts, with a clearly labelled demo mode.

The full application is being developed on a feature branch.

## Gemini GitHub Repository Bridge

A Gemini + PyGithub bridge with a protected Flask API and CLI for repository
inspection, code analysis, and explicitly requested single-file commits.

### Configuration and GitHub Secrets

Set these environment variables locally or in your host:
- GEMINI_API_KEY — key from Google AI Studio.
- GITHUB_TOKEN — fine-grained GitHub PAT with Contents read/write.
- DEFAULT_REPO — repository in owner/repository form.
- API_AUTH_TOKEN — long random token protecting Flask API routes.
- FLASK_SECRET_KEY — separate Flask signing secret.
- GEMINI_MODEL — optional model override; defaults to gemini-2.5-flash.

For Actions, open Settings → Secrets and variables → Actions and add:
- GEMINI_API_KEY
- GH_PAT — fine-grained PAT scoped to this repository with Contents: Read and write.

The workflow maps GH_PAT to GITHUB_TOKEN. Never store credentials in source
files, workflow inputs, issue text, or logs. Keep .env private and untracked.

### Local setup

Use Python 3.11+:

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env

Edit .env with real credentials. Analyze a file:

    python cli_assistant.py --repo owner/repository --prompt "Review this module" --target-file src/app.py --action-mode analyze

Explicitly request a commit:

    python cli_assistant.py --repo owner/repository --prompt "Add input validation" --target-file src/app.py --action-mode edit_commit --commit-message "Improve input validation"

On a phone, a Python terminal such as Termux can run the same commands after
installing Python and requirements. Keep .env private.

### Flask API

Start locally:

    gunicorn --bind 0.0.0.0:5000 app:app

The root health endpoint is public. Other endpoints require
X-API-Key: YOUR_API_AUTH_TOKEN or Authorization: Bearer YOUR_API_AUTH_TOKEN.

- GET / — health check
- GET /repo/files?path=src&ref=main — list files/directories
- GET /repo/read?path=src/app.py — read a UTF-8 file
- POST /repo/write — JSON: path, content, message; optional repo and branch
- POST /repo/delete — JSON: path, message; optional repo and branch
- POST /ai/repo-task — JSON: prompt, target_file, action_mode; optional commit_message, repo and branch

Deploy on Render as a Web Service. Build command: pip install -r requirements.txt.
Start command: gunicorn --bind 0.0.0.0:$PORT app:app. Configure secrets in the
Render dashboard and enable HTTPS.

### GitHub Actions

Open Actions → Gemini Repository Assistant → Run workflow. Enter task_prompt,
optionally target_file, and choose analyze or edit_commit. The workflow requires
GEMINI_API_KEY and GH_PAT. Review generated commits and run tests before merging.

### Safeguards

- API fails closed if API_AUTH_TOKEN is missing.
- Use a narrowly scoped PAT for the intended repository only.
- Generated code is never executed by the bridge.
- Review changes and run tests before relying on them.
- UTF-8 text files only; binary files and recursive directory deletion are unsupported.
