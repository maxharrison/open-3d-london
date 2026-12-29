"""The Palace of Westminster from the outside, in six models that stand side by side. The Clock Tower has its own,
elizabeth-tower. This script writes all files. Each part is in a module of its own, and palace.py holds what they share."""

from importlib import import_module
from pathlib import Path

FOLDER = Path(__file__).parent
# Each part with the point of the National Grid where its model has its origin.
PARTS = {"river": (530308, 179490), "victoria-tower": (530222, 179375),
         "central-tower": (530263, 179494), "lords": (530250, 179420),
         "commons": (530275, 179580), "hall": (530214, 179545)}

for name, origin in PARTS.items():
    part = import_module(name.replace("-", "_"))
    part.full().save(FOLDER / f"palace-{name}.glb", origin)
    part.far().save(FOLDER / f"palace-{name}-far.glb", origin)
