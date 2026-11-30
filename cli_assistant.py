"""CLI for local use and GitHub Actions."""
import argparse
import json
import os
import sys
from dotenv import load_dotenv
from gemini_github_bridge import GeminiGitHubBridge

load_dotenv()


def main():
    parser = argparse.ArgumentParser(description="Gemini repository assistant")
    parser.add_argument("--repo", default=os.getenv("DEFAULT_REPO"))
    parser.add_argument("--prompt", default=os.getenv("TASK_PROMPT"))
    parser.add_argument("--target-file", default=os.getenv("TARGET_FILE"))
    parser.add_argument("--action-mode", choices=("analyze", "edit_commit"),
                        default=os.getenv("ACTION_MODE", "analyze"))
    parser.add_argument("--commit-message", default=os.getenv("COMMIT_MESSAGE"))
    parser.add_argument("--branch", default=os.getenv("GITHUB_REF_NAME"))
    args = parser.parse_args()
    if not args.prompt:
        parser.error("--prompt or TASK_PROMPT is required")
    try:
        result = GeminiGitHubBridge(args.repo).repo_task(
            args.prompt, args.target_file, args.action_mode, args.commit_message, args.branch)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
