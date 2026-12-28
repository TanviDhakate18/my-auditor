Automated Code Auditor

A two-layer Pull Request code auditor built with Semgrep, Gemini (gemini-3.5-flash-lite), and GitHub Actions. Every time a Pull Request is opened or updated, it scans the changed lines (git diff), posts a structured review comment on the PR, and blocks merging when high-severity issues are found.

How It Works

1. Opening or updating a Pull Request triggers .github/workflows/code-audit.yml.
2. GitHub Actions generates pr.diff against the base branch so only changed code is reviewed.
3. auditor.py runs Semgrep (--config auto --json) for deterministic static checks.
4. Gemini combines rules.md, Semgrep notes, and pr.diff to return a structured JSON report (block_merge, summary, and findings).
5. The script posts the report as a comment on the Pull Request and exits with code 1 if block_merge is true.

Project Structure

my-auditor/
├── .github/
│   └── workflows/
│       └── code-audit.yml   # Runs the audit on Pull Requests
├── auditor.py               # Hybrid Semgrep + Gemini PR auditor
├── check.py                 # Local CLI script for testing single files
├── requirements.txt         # Python dependencies
├── rules.md                 # Custom audit rules
└── sample.py                # Sample script used to test the pipeline


Setup

1. Run locally

powershell
pip install -r requirements.txt
pip install semgrep
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
python check.py sample.py
Use code with caution.

2. Enable on GitHub Pull Requests

1. Push this repository to GitHub.
2. Go to Settings -> Secrets and variables -> Actions -> New repository secret.
3. Add a secret named GEMINI_API_KEY with your Google AI Studio API key.
4. Optional: Under Settings -> Rules -> Rulesets, require the audit status check on main so failing Pull Requests cannot be merged until fixed.

Customizing Rules

Edit rules.md to add project-specific checks (such as secret detection, SQL query safety, input validation, or error-handling standards).
