"""Shared asset helper for story_build.py and harness_surfaces_build.py: the Snowflake mark."""
import re
from pathlib import Path

HERE = Path(__file__).parent
# Snowflake mark: the wordmark's single path, cropped by viewBox to the symbol and recolored blue.
MARK = re.search(r'<path[^>]*/>', (HERE / "snowflake-white.svg").read_text(), re.S).group(0)
MARK = MARK.replace('class="cls-1"', 'fill="#29B5E8" fill-rule="evenodd"')
