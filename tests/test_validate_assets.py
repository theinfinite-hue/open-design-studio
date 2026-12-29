import json
import sys
import tempfile
import os
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from validate_assets import _safe_repo_path, load_json, resolve_asset_path, validate_svg


class PathValidationTests(unittest.TestCase):
    def test_rejects_parent_traversal_and_absolute_paths(self):
        for value in ("../secret", "/tmp/file", "assets/../../secret"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                _safe_repo_path(value)

    def test_accepts_repository_relative_path(self):
        self.assertEqual(_safe_repo_path("assets/icon.svg").as_posix(), "assets/icon.svg")

    def test_rejects_symlink_escape(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            (root / "linked").symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "symlink"):
                resolve_asset_path(root, "linked/secret.json")


class JsonValidationTests(unittest.TestCase):
    def test_rejects_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.json"
            path.write_text('{"version": 1, "version": 2}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_json(path)


class SvgValidationTests(unittest.TestCase):
    def _validate(self, markup):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "asset.svg"
            path.write_text(markup, encoding="utf-8")
            return validate_svg(path)

    def test_accepts_well_formed_svg_with_viewbox(self):
        markup = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>Mark</title></svg>'
        self.assertEqual(self._validate(markup), [])

    def test_rejects_script_and_external_reference(self):
        markup = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><script/><image href="https://example.com/x.png"/></svg>'
        errors = self._validate(markup)
        self.assertTrue(any("script" in error for error in errors))
        self.assertTrue(any("external href" in error for error in errors))

    def test_rejects_svg_without_accessible_title(self):
        markup = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle r="4"/></svg>'
        self.assertTrue(any("accessible title" in error for error in self._validate(markup)))

    def test_rejects_duplicate_svg_ids(self):
        markup = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><g id="same"/><g id="same"/></svg>'
        errors = self._validate(markup)
        self.assertTrue(any("duplicate element id" in error for error in errors))


    def test_accepts_safe_local_style_block(self):
        markup = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>Mark</title><style>.shape { fill: #fff; }</style></svg>'
        self.assertEqual(self._validate(markup), [])

    def test_rejects_protocol_relative_style_url(self):
        markup = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>Mark</title><style>.shape { fill: url(//example.com/p.svg); }</style></svg>'
        errors = self._validate(markup)
        self.assertTrue(any("external CSS resources" in error for error in errors))

    def test_rejects_invalid_viewbox_contents(self):
        for view_box in ("nonsense", "0 0 -10 10", "0 0 10", "0 0 10 0"):
            with self.subTest(view_box=view_box):
                markup = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}"><title>Mark</title></svg>'
                self.assertTrue(any("viewBox must contain four numbers" in error for error in self._validate(markup)))

    def test_rejects_empty_accessible_title(self):
        markup = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>   </title></svg>'
        self.assertTrue(any("non-empty text" in error for error in self._validate(markup)))


if __name__ == "__main__":
    unittest.main()
