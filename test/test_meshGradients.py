import pathlib
import pytest

from gt7_output import GT7Output
from InkscapeHarness import (
    run_gt7_test,
    discover_svg_files
)

TEST_SUITE = pathlib.Path(__file__).resolve().parents[1] / "assets" / "meshGradients"

MESH_GRADIENT_THRESHOLDS = { "*": 0.8  }

if not TEST_SUITE.exists():
    pytest.skip(f"Missing asset suite: {TEST_SUITE}", allow_module_level=True)

cases, ids = discover_svg_files(TEST_SUITE)


def test_mesh_triangle_expansion_overlaps_shared_edges():
    triangle_a = ((0.0, 0.0), (2.0, 0.0), (2.0, 2.0))
    triangle_b = ((0.0, 0.0), (2.0, 2.0), (0.0, 2.0))
    expanded_a = GT7Output._expand_triangle(triangle_a, 0.1)
    expanded_b = GT7Output._expand_triangle(triangle_b, 0.1)

    def contains(point, triangle):
        crosses = [
            (triangle[(i + 1) % 3][0] - triangle[i][0])
            * (point[1] - triangle[i][1])
            - (triangle[(i + 1) % 3][1] - triangle[i][1])
            * (point[0] - triangle[i][0])
            for i in range(3)
        ]
        return min(crosses) >= -1e-9 or max(crosses) <= 1e-9

    offset = 0.05 / 2**0.5
    points = ((1 + offset, 1 - offset), (1 - offset, 1 + offset))
    assert all(contains(point, expanded_a) for point in points)
    assert all(contains(point, expanded_b) for point in points)


@pytest.mark.parametrize("case_name, svg_path", cases, ids=ids)
def test_svg_case(case_name, svg_path, assets_root, request):
    result = run_gt7_test(TEST_SUITE.name, case_name, svg_path, assets_root, thresholds=MESH_GRADIENT_THRESHOLDS)
    request.node.gt7_result = result


