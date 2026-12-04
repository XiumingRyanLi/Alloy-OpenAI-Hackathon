"""Give each checkout a stable, distinct Antioch project identity."""

from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    target = ROOT / "antioch.yaml"
    if target.exists():
        print(f"Keeping existing {target}")
        return
    template = (ROOT / "antioch.example.yaml").read_text()
    project_id = f"alloy-{uuid4().hex}"
    target.write_text(template.replace("alloy-REPLACE-WITH-UNIQUE-ID", project_id))
    print(f"Created {target}; keep it local and do not commit it")


if __name__ == "__main__":
    main()
