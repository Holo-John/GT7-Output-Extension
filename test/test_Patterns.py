import pathlib
import pytest

from InkscapeHarness import (
    run_gt7_test,
    discover_svg_files
)

TEST_SUITE = pathlib.Path("assets/pattern")

# Bug in Inkscape, not resolving the gradient chain correctly, while GT7OE computes this as per SVG spec
PATTERN_THRESHOLDS = { 
    "race_flags.svg": 0.87,
    "pattern-with-gradient-chain.svg": 0.8,
    "viewbox-solid.svg": 0.8,
    "viewbox-gradient.svg": 0.8 
}

cases, ids = discover_svg_files(TEST_SUITE)

@pytest.mark.parametrize("case_name, svg_path", cases, ids=ids)
def test_svg_case(case_name, svg_path, assets_root, request):
    result = run_gt7_test(TEST_SUITE.name, case_name, svg_path, assets_root, thresholds=PATTERN_THRESHOLDS)
    request.node.gt7_result = result
