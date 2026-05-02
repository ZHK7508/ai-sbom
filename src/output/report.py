"""JSON report writer."""

import json
from pathlib import Path
from src.models import InventoryReport


def write(report: InventoryReport, output_path: Path) -> None:
    output_path.write_text(
        json.dumps(report.model_dump(), indent=2, default=str)
    )
