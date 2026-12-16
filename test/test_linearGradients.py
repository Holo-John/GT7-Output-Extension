import pathlib
import pytest
import inkex

from InkscapeHarness import (
    run_gt7_test,
    discover_svg_files
)
from gt7_output import GT7Output

TEST_SUITE = pathlib.Path("assets/linearGradients")

cases, ids = discover_svg_files(TEST_SUITE)

@pytest.mark.parametrize("case_name, svg_path", cases, ids=ids)
def test_svg_case(case_name, svg_path, assets_root, request):
    result = run_gt7_test(TEST_SUITE.name, case_name, svg_path, assets_root)
    request.node.gt7_result = result

    if case_name == "Fahrschule":
        extension = GT7Output()
        extension.svg = inkex.load_svg(result.output_svg).getroot()
        assert not any(
            extension.stroke_has_multiple_gradient_stops(node)
            for node in extension.svg.iter()
        )
