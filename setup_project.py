"""Create the folder structure of the project (run it once)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent

# 1. Folders
for folder in ["data/raw", "notebooks", "src/ecommerce", "tests"]:
    (ROOT / folder).mkdir(parents=True, exist_ok=True)
    print("Folder ready:", folder)

# 2. Package file
init = ROOT / "src" / "ecommerce" / "__init__.py"
if not init.exists():
    init.write_text(
        '"""Sales, marketing and conversion analysis of an e-commerce store."""\n'
        "\n"
        '__version__ = "0.1.0"\n',
        encoding="utf-8",
    )
    print("Created:", init.relative_to(ROOT))

# 3. Ignore the data folder in Git
gitignore = ROOT / ".gitignore"
text = gitignore.read_text(encoding="utf-8")
if "data/" not in text.splitlines():
    if not text.endswith("\n"):
        text += "\n"
    text += (
        "\n# Raw and processed data (downloaded from Maven Analytics)\ndata/\n"
    )
    gitignore.write_text(text, encoding="utf-8")
    print("Added data/ to .gitignore")
else:
    print(".gitignore already ignores data/")
