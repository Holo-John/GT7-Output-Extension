import pathlib
import pytest

from InkscapeHarness import (
    run_gt7_test,
    discover_svg_files
)

TEST_SUITE = pathlib.Path("assets/clippaths")

cases, ids = discover_svg_files(TEST_SUITE)

SSIM_THRESHOLDS = {
    "Bilstein_logo.svg": 0.95,
    "*": 0.90,
}

@pytest.mark.parametrize("case_name, svg_path", cases, ids=ids)
def test_svg_case(case_name, svg_path, assets_root, request):
    result = run_gt7_test(
        TEST_SUITE.name,
        case_name,
        svg_path,
        assets_root,
        thresholds=SSIM_THRESHOLDS,
    )
    request.node.gt7_result = result


    
