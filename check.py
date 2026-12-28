import subprocess
from google import genai

with open("sample.py", "r", encoding="utf-8") as f:
  code = f.read()

static_check = subprocess.run(
    ["semgrep", "--config", "auto", "--quiet", "sample.py"],
    capture_output=True,
    text=True,
)

client = genai.Client()
reply = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=(
        "List every bug or security mistake in this code in simple words "
        "and show the fixed code.\n\n"
        f"Static scanner notes:\n{static_check.stdout}\n\n"
        f"Code:\n{code}"
    ),
)

print(reply.text)