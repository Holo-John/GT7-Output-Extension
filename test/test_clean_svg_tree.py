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
