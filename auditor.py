import json
import os
import subprocess
import sys
import requests
from google import genai
from google.genai import types

def run_semgrep() -> str:
    try:
        proc = subprocess.run(
            ["semgrep", "--config", "auto", "--json", "--quiet"],
            capture_output=True,
            text=True,
            timeout=180,
        )
        return proc.stdout[:12000] if proc.stdout else "No Semgrep findings."
    except Exception as err:
        return f"Semgrep skipped: {err}"

def audit_diff(diff_text: str, rules_text: str, semgrep_text: str) -> dict:
    client = genai.Client()
    prompt = f"""
You are a strict automated code auditor. Audit ONLY the provided git diff against the rules.
Also include relevant static-analysis notes below.

RULES:
{rules_text}

SEMGREP OUTPUT:
{semgrep_text}

GIT DIFF:
{diff_text[:30000]}
"""
    schema = types.Schema(
        type=types.Type.OBJECT,
        properties={
            "block_merge": types.Schema(type=types.Type.BOOLEAN),
            "summary": types.Schema(type=types.Type.STRING),
            "findings": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "severity": types.Schema(type=types.Type.STRING),
                        "file": types.Schema(type=types.Type.STRING),
                        "issue": types.Schema(type=types.Type.STRING),
                        "fix": types.Schema(type=types.Type.STRING),
                    },
                    required=["severity", "file", "issue", "fix"],
                ),
            ),
        },
        required=["block_merge", "summary", "findings"],
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.1,
        ),
    )
    return json.loads(response.text)

def post_pr_comment(report: dict) -> None:
    token = os.environ["GITHUB_TOKEN"]
    repo = os.environ["GITHUB_REPOSITORY"]
    pr_number = os.environ["PR_NUMBER"]

    lines = [
        "### Automated Code Audit Report",
        report["summary"],
        "",
    ]
    for f in report["findings"]:
        lines.append(
            f"- **[{f['severity'].upper()}] `{f['file']}`**: {f['issue']} — *Fix:* {f['fix']}"
        )
    host = "api." + "github.com"
    url = f"https://{host}/repos/{repo}/issues/{pr_number}/comments"
    resp = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
        json={"body": "\n".join(lines)},
        timeout=30,
    )
    resp.raise_for_status()

def main() -> None:
    diff_path = os.environ["DIFF_PATH"]
    with open(diff_path, "r", encoding="utf-8", errors="replace") as f:
        diff_text = f.read().strip()

    if not diff_text:
        print("Empty diff; nothing to audit.")
        return

    with open("rules.md", "r", encoding="utf-8") as f:
        rules_text = f.read()

    semgrep_text = run_semgrep()
    report = audit_diff(diff_text, rules_text, semgrep_text)
    post_pr_comment(report)

    if report.get("block_merge"):
        sys.exit(1)

if __name__ == "__main__":
    main()

