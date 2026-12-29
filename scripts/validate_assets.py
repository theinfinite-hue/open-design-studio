#!/usr/bin/env python3
"""Validate Open Design Studio metadata and editable SVG source without dependencies."""
from __future__ import annotations

import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath
from typing import Any


class DuplicateKeyError(ValueError):
    pass


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)


def _safe_repo_path(value: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if not value or path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise ValueError(f"unsafe repository-relative path: {value!r}")
    return path


def resolve_asset_path(root: Path, value: str) -> Path:
    relative = _safe_repo_path(value)
    resolved_root = root.resolve()
    candidate = root
    for part in relative.parts:
        candidate = candidate / part
        if candidate.is_symlink():
            raise ValueError(f"symlink asset paths are not allowed: {value!r}")
    resolved = candidate.resolve(strict=False)
    if not resolved.is_relative_to(resolved_root):
        raise ValueError(f"asset path escapes repository root: {value!r}")
    return candidate


def validate_svg(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        return [f"{path}: invalid SVG/XML: {exc}"]

    if root.tag != "{http://www.w3.org/2000/svg}svg":
        errors.append(f"{path}: root element must be SVG")
    view_box = root.attrib.get("viewBox")
    if not view_box:
        errors.append(f"{path}: viewBox is required")
    else:
        try:
            values = [float(part) for part in re.split(r"[\s,]+", view_box.strip())]
            if len(values) != 4 or not all(math.isfinite(value) for value in values) or values[2] <= 0 or values[3] <= 0:
                raise ValueError
        except ValueError:
            errors.append(f"{path}: viewBox must contain four numbers with positive width and height")
    titles = [child for child in root if child.tag.rsplit("}", 1)[-1].lower() == "title"]
    if not any((title.text or "").strip() for title in titles):
        errors.append(f"{path}: accessible title element with non-empty text is required")

    ids: set[str] = set()
    for element in root.iter():
        style_text = "".join(element.itertext()).lower()
        if element.tag.rsplit("}", 1)[-1].lower() == "style" and (
            "@import" in style_text or "http://" in style_text or "https://" in style_text
            or "url(//" in style_text
        ):
            errors.append(f"{path}: external CSS resources are not allowed")
        if element.tag.rsplit("}", 1)[-1].lower() in {"script", "foreignobject"}:
            errors.append(f"{path}: disallowed element <{element.tag.rsplit('}', 1)[-1]}>")
        element_id = element.attrib.get("id")
        if element_id:
            if element_id in ids:
                errors.append(f"{path}: duplicate element id {element_id!r}")
            ids.add(element_id)
        for attr, value in element.attrib.items():
            local_attr = attr.rsplit("}", 1)[-1].lower()
            if local_attr == "href" and not value.startswith("#"):
                errors.append(f"{path}: external href is not allowed: {value!r}")
            if local_attr.startswith("on"):
                errors.append(f"{path}: event-handler attribute is not allowed: {attr}")
            if "url(" in value.lower() and re.search(r"url\(\s*['\"]?(?:https?:|//)", value, re.I):
                errors.append(f"{path}: external CSS resource is not allowed")
    return errors


def validate_repository(root: Path) -> list[str]:
    errors: list[str] = []
    required = [
        "foundations/design-tokens.json",
        "foundations/tokens.css",
        "foundations/component-library.json",
        "provenance/PROVENANCE.json",
        "ASSET_POLICY.md",
    ]
    for relative in required:
        if not (root / relative).is_file():
            errors.append(f"missing required file: {relative}")

    for path in sorted(root.rglob("*.json")):
        if any(part in {".git", "node_modules"} for part in path.parts):
            continue
        try:
            load_json(path)
        except (OSError, UnicodeError, json.JSONDecodeError, DuplicateKeyError) as exc:
            errors.append(f"{path.relative_to(root)}: invalid JSON: {exc}")

    provenance_path = root / "provenance/PROVENANCE.json"
    if provenance_path.is_file():
        try:
            provenance = load_json(provenance_path)
            if not isinstance(provenance, dict) or not isinstance(provenance.get("assets"), list):
                errors.append("provenance/PROVENANCE.json: assets must be an array")
            else:
                seen: set[str] = set()
                for index, asset in enumerate(provenance["assets"]):
                    prefix = f"provenance asset[{index}]"
                    if not isinstance(asset, dict):
                        errors.append(f"{prefix}: entry must be an object")
                        continue
                    asset_id = asset.get("id")
                    if not isinstance(asset_id, str) or not asset_id.strip():
                        errors.append(f"{prefix}: id must be a non-empty string")
                    elif asset_id in seen:
                        errors.append(f"{prefix}: duplicate id {asset_id!r}")
                    else:
                        seen.add(asset_id)
                    for field in ("path", "kind", "origin", "creator", "license"):
                        if not isinstance(asset.get(field), str) or not asset[field].strip():
                            errors.append(f"{prefix}: {field} must be a non-empty string")
                    asset_path = asset.get("path")
                    if isinstance(asset_path, str):
                        try:
                            target = resolve_asset_path(root, asset_path)
                            if not target.is_file():
                                errors.append(f"{prefix}: referenced asset does not exist: {asset_path}")
                            elif target.suffix.lower() == ".svg":
                                errors.extend(validate_svg(target))
                        except ValueError as exc:
                            errors.append(f"{prefix}: {exc}")
        except (OSError, UnicodeError, json.JSONDecodeError, DuplicateKeyError) as exc:
            errors.append(f"provenance/PROVENANCE.json: {exc}")

    tokens = root / "foundations/tokens.css"
    if tokens.is_file() and not re.search(r":root\s*\{", tokens.read_text(encoding="utf-8")):
        errors.append("foundations/tokens.css: expected a :root token block")
    return errors


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errors = validate_repository(root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Validation failed: {len(errors)} issue(s).", file=sys.stderr)
        return 1
    print("Open Design Studio assets and provenance: valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
