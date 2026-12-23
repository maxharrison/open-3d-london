"""Convert coordinates with the Ordnance Survey's OSTN15 grid. Import this before running a GDAL command.

rasterio brings its own copy of PROJ, which cannot see the grid, so convert with GDAL commands instead."""

import os
import sys
from pathlib import Path

GRID = Path("data/raw/proj/uk_os_OSTN15_NTv2_OSGBtoETRS.tif").resolve()
if not GRID.exists():
    sys.exit(f"{GRID} is missing. Run ./scripts/grid.sh to download it.")
os.environ["PROJ_USER_WRITABLE_DIRECTORY"] = str(GRID.parent)
# Fail instead of falling back to a rougher conversion.
os.environ["PROJ_ONLY_BEST_DEFAULT"] = "YES"
