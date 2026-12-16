import inkex

from gt7_output import GT7Output


def test_sweep_rounds_compact_path_only_after_structural_cleanup():
    svg = inkex.etree.fromstring(
        b"""<svg xmlns="http://www.w3.org/2000/svg">
          <path id="p" d="m 59.008241,19.174376 c 2.241564,-2.562406 5.761804,-3.628872 9.069834,-2.562406" />
          <metadata />
        </svg>"""
    )
    extension = GT7Output()
    extension.parse_arguments(
        ["--compress_output", "true", "--rounding_precision", "3"]
    )
    extension.svg = svg

    extension.sweep_svg_tree()

    path = svg.xpath('//*[local-name()="path"]')[0]
    assert path.get("d") == "m59.008,19.174 c2.242,-2.562 5.762,-3.629 9.07,-2.562"
    assert not svg.xpath('//*[local-name()="metadata"]')


def test_stroke_conversion_predicate_is_limited_to_gt7_unsupported_strokes():
    svg = inkex.etree.fromstring(
        b"""<svg xmlns="http://www.w3.org/2000/svg">
          <path id="plain" d="M0 0L10 10" stroke="#f00" stroke-width="2"/>
          <path id="butt" d="M0 0L10 10" stroke="#f00" stroke-linecap="butt"/>
          <path id="round" d="M0 0L10 10" stroke="#f00" stroke-linecap="round"/>
          <path id="dashes" d="M0 0L10 10" stroke="#f00" stroke-dasharray="2 1"/>
          <path id="dash-none" d="M0 0L10 10" stroke="#f00" stroke-dasharray="none"/>
          <path id="zero" d="M0 0L10 10" stroke="#f00" stroke-width="0" stroke-linecap="square"/>
          <path id="marked-dashes" d="M0 0L10 10" stroke="#f00"
                stroke-dasharray="2 1" marker-start="url(#dot)" marker-mid="url(#dot)"/>
        </svg>"""
    )
    extension = GT7Output()
    extension.parse_arguments(["--compress_output", "true"])
    extension.svg = svg
    nodes = {el.get("id"): el for el in svg.iter() if el.get("id")}

    assert not extension.stroke_requires_conversion(nodes["plain"])
    assert not extension.stroke_requires_conversion(nodes["butt"])
    assert extension.stroke_requires_conversion(nodes["round"])
    assert extension.stroke_requires_conversion(nodes["dashes"])
    assert not extension.stroke_requires_conversion(nodes["dash-none"])
    assert not extension.stroke_requires_conversion(nodes["zero"])
    assert extension.stroke_requires_conversion(nodes["marked-dashes"])


def test_multi_stop_gradient_stroke_detects_linear_radial_and_inherited_paints():
    svg = inkex.etree.fromstring(
        b"""<svg xmlns="http://www.w3.org/2000/svg"
                xmlns:xlink="http://www.w3.org/1999/xlink">
          <defs>
            <linearGradient id="linear-multi">
              <stop offset="0" stop-color="#000"/>
              <stop offset=".5" stop-color="#888"/>
              <stop offset="1" stop-color="#fff"/>
            </linearGradient>
            <linearGradient id="linear-two">
              <stop offset="0" stop-color="#000"/>
              <stop offset="1" stop-color="#fff"/>
            </linearGradient>
            <radialGradient id="radial-multi">
              <stop offset="0" stop-color="#000"/>
              <stop offset=".5" stop-color="#888"/>
              <stop offset="1" stop-color="#fff"/>
            </radialGradient>
            <radialGradient id="radial-linked" xlink:href="#radial-multi"/>
          </defs>
          <path id="linear" d="M0 0L10 10" stroke="url(#linear-multi)"/>
          <path id="two" d="M0 0L10 10" stroke="url(#linear-two)"/>
          <g stroke="url(#radial-linked)" stroke-width="2">
            <path id="radial" d="M0 0L10 10"/>
            <path id="zero" d="M0 0L10 10" stroke-width="0"/>
          </g>
        </svg>"""
    )
    extension = GT7Output()
    extension.svg = svg
    nodes = {el.get("id"): el for el in svg.iter() if el.get("id")}

    assert extension.stroke_has_multiple_gradient_stops(nodes["linear"])
    assert extension.stroke_has_multiple_gradient_stops(nodes["radial"])
    assert not extension.stroke_has_multiple_gradient_stops(nodes["two"])
    assert not extension.stroke_has_multiple_gradient_stops(nodes["zero"])


def test_gradient_segment_maps_two_stops_to_their_original_coordinates():
    svg = inkex.etree.fromstring(
        b'<svg xmlns="http://www.w3.org/2000/svg"><defs/></svg>'
    )
    extension = GT7Output()
    extension.parse_arguments(["--rounding_precision", "3"])
    extension.svg = svg
    defs = svg.find("{http://www.w3.org/2000/svg}defs")
    assert defs is not None

    linear = inkex.etree.fromstring(
        b"""<linearGradient xmlns="http://www.w3.org/2000/svg" id="linear"
             gradientUnits="userSpaceOnUse" x1="10" y1="20" x2="110" y2="220">
          <stop offset=".25" stop-color="#f00"/>
          <stop offset=".75" stop-color="#00f"/>
        </linearGradient>"""
    )
    radial = inkex.etree.fromstring(
        b"""<radialGradient xmlns="http://www.w3.org/2000/svg" id="radial"
             gradientUnits="userSpaceOnUse" cx="100" cy="120" fx="20" fy="40" r="80">
          <stop offset=".25" stop-color="#f00"/>
          <stop offset=".75" stop-color="#00f"/>
        </radialGradient>"""
    )
    defs.extend((linear, radial))
    gradients = {"linear": linear, "radial": radial}

    def as_float(value: object) -> float:
        assert isinstance(value, str)
        return float(value)

    for gradient_id in ("linear", "radial"):
        source = gradients[gradient_id]
        stops = extension.parse_and_sort_stops(source)
        band = inkex.PathElement()
        extension.assign_gradient_segment(
            band, source, stops[0][0], stops[0][1], stops[1][0], stops[1][1]
        )
        fill = band.get("fill")
        assert fill is not None
        segment_id = extension.url_to_id(fill)
        assert segment_id is not None
        segment = extension.find_node(segment_id)
        assert segment is not None
        assert [
            as_float(stop.get("offset"))
            for stop in segment.findall("{http://www.w3.org/2000/svg}stop")
        ] == [0.0, 1.0]

        if gradient_id == "linear":
            assert [
                as_float(segment.get(attr)) for attr in ("x1", "y1", "x2", "y2")
            ] == [
                35.0,
                70.0,
                85.0,
                170.0,
            ]
        else:
            assert [
                as_float(segment.get(attr))
                for attr in ("fx", "fy", "cx", "cy", "r")
            ] == [40.0, 60.0, 80.0, 100.0, 40.0]


def test_removing_node_clears_pending_entries_for_removed_subtree():
    svg = inkex.etree.fromstring(
        b'<svg xmlns="http://www.w3.org/2000/svg"/>'
    )
    extension = GT7Output()
    extension.svg = svg
    extension._reference_traversal_active = True

    removed = inkex.Group()
    child = inkex.Group()
    grandchild = inkex.PathElement()
    sibling = inkex.Group()
    extension.add_node(removed, svg)
    extension.add_node(child, removed)
    extension.add_node(grandchild, child)
    extension.add_node(sibling, svg)

    extension.remove_node(removed)

    assert removed.getparent() is None
    assert len(extension._pending_nodes) == 1
    assert next(iter(extension._pending_nodes)) is svg
    assert extension._pending_nodes[svg] == [sibling]


def test_adding_generated_node_replaces_temporary_ids_in_subtree():
    svg = inkex.etree.fromstring(
        b"""<svg xmlns="http://www.w3.org/2000/svg">
          <g id="G1"><path id="P1" d="M0 0L1 1"/></g>
        </svg>"""
    )
    extension = GT7Output()
    extension.svg = svg

    generated = inkex.Group()
    generated.set("id", "temporary-group")
    child = inkex.PathElement()
    child.set("id", "temporary-path")
    child.set("d", "M1 1L2 2")
    generated.append(child)

    extension.add_node(extension._pop_all_ids(generated), svg)

    assert generated.get("id") == "G2"
    assert child.get("id") == "P2"
    assert extension.find_node("temporary-group") is None
    assert extension.find_node("temporary-path") is None
