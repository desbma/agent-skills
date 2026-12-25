#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["coloraide==8.18"]
# ///
"""Tests for the dark SVG script."""

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from coloraide import Color

SCRIPT = Path(__file__).with_name("svg-dark")


def convert(body: str) -> str:
    """Return the dark version of an SVG drawing with the given body."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        light, dark = Path(tmp_dir, "light.svg"), Path(tmp_dir, "dark.svg")
        light.write_text(f'<svg width="1pt">{body}</svg>')
        subprocess.run(
            [SCRIPT, light, dark],
            check=True,
            stdin=subprocess.DEVNULL,
            capture_output=True,
        )
        return dark.read_text()


def color(svg: str, attribute: str) -> Color:
    """Return the last color an SVG gives to an attribute, in OKLCH."""
    return Color(re.findall(rf'{attribute}="([^"]*)"', svg)[-1]).convert("oklch")


class TestSvgDark(unittest.TestCase):
    """SVG color conversion."""

    def test_pale_fill(self) -> None:
        """Turn a pale fill into a deep one, brown for yellow and of about the same hue for others."""
        for fill, hue in (
            ("#cfe2f3", 245),
            ("#ece3ff", 300),
            ("#daf3de", 160),
            ("#fff2cc", 77),
        ):
            with self.subTest(fill=fill):
                dark = color(convert(f'<path fill="{fill}"/>'), "fill")
                self.assertAlmostEqual(dark["lightness"], 0.34, delta=0.05)
                self.assertGreater(dark["chroma"], 0.05)
                self.assertAlmostEqual(dark["hue"], hue, delta=8)

    def test_gray_fill(self) -> None:
        """Turn a pale gray fill into a deep blueish gray, darker than colored fills."""
        for fill in ("#f4f4f4", "#f5f5f2"):
            with self.subTest(fill=fill):
                dark = color(convert(f'<path fill="{fill}"/>'), "fill")
                self.assertLess(dark["lightness"], 0.27)
                self.assertAlmostEqual(dark["chroma"], 0.02, delta=0.01)
                self.assertAlmostEqual(dark["hue"], 253, delta=8)

    def test_colored_outline(self) -> None:
        """Deepen a pale fill and lighten its stronger outline without dulling it."""
        svg = convert('<path fill="#ccddff" stroke="#336699"/>')
        fill, stroke = color(svg, "fill"), color(svg, "stroke")
        self.assertLess(fill["lightness"], 0.4)
        self.assertGreater(stroke["lightness"], 0.7)
        self.assertAlmostEqual(fill["chroma"], 0.065, delta=0.01)
        self.assertAlmostEqual(stroke["chroma"], 0.10, delta=0.01)

    def test_gradient(self) -> None:
        """Convert the color of a gradient stop like a fill, and leave the reference to the gradient alone."""
        svg = convert(
            '<stop style="stop-color:#cfe2f3;stop-opacity:1.;"/><path fill="url(#a)"/>'
        )
        dark = color(convert('<path fill="#cfe2f3"/>'), "fill")
        stop = dark.convert("srgb").to_string(hex=True)
        self.assertIn(f'<stop style="stop-color:{stop};stop-opacity:1.;"/>', svg)
        self.assertIn('<path fill="url(#a)"/>', svg)

    def test_named_color(self) -> None:
        """Convert a color given by name like its hexadecimal value."""
        self.assertEqual(
            convert('<path fill="lightgrey"/>'), convert('<path fill="#d3d3d3"/>')
        )

    def test_black_line(self) -> None:
        """Lighten a black stroke without adding a fill."""
        svg = convert('<path fill="none" stroke="black"/>')
        self.assertGreater(color(svg, "stroke")["lightness"], 0.9)
        self.assertIn('<path fill="none"', svg)

    def test_text_without_color(self) -> None:
        """Lighten default-colored text without changing its content."""
        svg = convert("<text>black</text>")
        self.assertGreater(color(svg, "fill")["lightness"], 0.9)
        self.assertIn("<text>black</text>", svg)


if __name__ == "__main__":
    unittest.main()
