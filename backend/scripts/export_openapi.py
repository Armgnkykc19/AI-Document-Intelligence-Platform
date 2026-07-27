import json
import sys
from pathlib import Path


backend_dir = Path(__file__).resolve().parents[1]

if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))


from app.main import app


output_path = (
    backend_dir
    / "docs"
    / "openapi.json"
)

output_path.parent.mkdir(
    parents=True,
    exist_ok=True,
)

with output_path.open(
    "w",
    encoding="utf-8",
) as file:
    json.dump(
        app.openapi(),
        file,
        indent=2,
        ensure_ascii=False,
    )

print(
    f"OpenAPI schema exported to: "
    f"{output_path}"
)
