# Imported from PatZilla.
# Upstream: https://github.com/ip-tools/patzilla/blob/main/docs/myst_includes.py
# Source: https://github.com/ip-tools/patzilla/raw/refs/heads/main/docs/myst_includes.py
# Commit: 6a015547708468cf9246a3850fcdbebfc05bf541
#
"""Expand standalone MyST includes before Markdown parsing.

Shared resource pages use MyST ``{include}`` directives so link definitions are
available across documents. This Sphinx extension inlines those directives in
the ``source-read`` event, before MyST parses the page, while honoring file
insertion restrictions and registering included files as dependencies.
"""

import re
import warnings
from pathlib import Path

from docutils import SettingsSpec, frontend
from docutils.parsers.rst import Parser as RstParser
from docutils.readers import standalone
from docutils.writers import html4css1

_MYST_INCLUDE_PATTERN = re.compile(
    r"^(?P<indent> {0,3})(?P<fence>`{3,})\{include\}\s+(?P<path>[^\s]+)\s*$"
)
_FENCE_PATTERN = re.compile(
    r"^ {0,3}(?P<fence>`{3,}|~{3,})(?P<info>.*)$"
)


def _strip_front_matter(text):
    """Remove leading YAML front matter from included Markdown."""
    # Drop included YAML front matter, such as the orphan marker.
    if text.startswith("---\n"):
        frontmatter_end = text.find("\n---\n", 4)
        if frontmatter_end != -1:
            return text[frontmatter_end + 5:]
    return text


def _resolve_include_path(app, directory, path):
    """Resolve an include path, anchoring leading slashes at the source root."""
    if path.startswith("/"):
        return (Path(app.srcdir) / path.lstrip("/")).resolve()
    return (directory / path).resolve()


def _scan_html_comment(line, in_comment):
    """Return whether an HTML comment remains open after *line*."""
    offset = 0
    while offset < len(line):
        if in_comment:
            end = line.find("-->", offset)
            if end == -1:
                return True
            in_comment = False
            offset = end + 3
        else:
            start = line.find("<!--", offset)
            if start == -1:
                return False
            in_comment = True
            offset = start + 4
    return in_comment


def _expand_includes(text, directory, app, include_chain=()):
    """Expand standalone MyST includes outside fences and HTML comments."""
    lines = text.splitlines(keepends=True)
    output = []
    fence = None
    in_comment = False
    index = 0
    while index < len(lines):
        raw_line = lines[index]
        line = raw_line.rstrip("\r\n")
        if fence is not None:
            match = _FENCE_PATTERN.match(line)
            if (
                match
                and match.group("fence")[0] == fence[0]
                and len(match.group("fence")) >= len(fence)
                and not match.group("info").strip()
            ):
                fence = None
            output.append(raw_line)
            index += 1
            continue

        if in_comment:
            in_comment = _scan_html_comment(line, True)
            output.append(raw_line)
            index += 1
            continue

        include = _MYST_INCLUDE_PATTERN.match(line)
        if include and index + 1 < len(lines):
            indent = include.group("indent")
            fence_text = include.group("fence")
            closing = lines[index + 1].rstrip("\r\n").rstrip(" \t")
            if closing == f"{indent}{fence_text}":
                include_path = _resolve_include_path(
                    app, directory, include.group("path")
                )
                if include_path in include_chain:
                    cycle = " -> ".join(
                        str(path) for path in (*include_chain, include_path)
                    )
                    raise ValueError(f"Cyclic MyST include: {cycle}")
                app.env.note_dependency(str(include_path))
                included = _strip_front_matter(
                    include_path.read_text(encoding="utf-8")
                )
                output.append(
                    _expand_includes(
                        included.lstrip("\n").rstrip() + "\n",
                        include_path.parent,
                        app,
                        (*include_chain, include_path),
                    )
                )
                index += 2
                continue

        fence_match = _FENCE_PATTERN.match(line)
        if fence_match:
            fence = fence_match.group("fence")
        else:
            in_comment = _scan_html_comment(line, in_comment)
        output.append(raw_line)
        index += 1
    return "".join(output)


class _MystParserSettings(SettingsSpec):
    """Expose the MyST parser configuration sections to docutils."""

    settings_spec = RstParser.settings_spec
    config_section = "myst parser"
    config_section_dependencies = ("parsers",)


def _file_insertion_enabled(app):
    """Return the effective publisher setting for inserting external files."""
    if not app.env.settings.get("file_insertion_enabled", True):
        return False
    # Sphinx applies docutils.conf overrides after source-read, so resolve the
    # parser, reader, and writer configuration here before reading includes.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        option_parser = frontend.OptionParser(
            components=(
                standalone.Reader(),
                _MystParserSettings(),
                html4css1.Writer(),
            ),
            defaults=app.env.settings,
            read_config_files=True,
        )
    return bool(option_parser.defaults.get("file_insertion_enabled", True))


def _expand_myst_includes(app, docname, source):
    """Inline MyST includes before parsing so link definitions are shared.

    Leave directives untouched when file insertion is disabled so the MyST
    parser enforces its own include restriction before any file is read.
    """
    if not _file_insertion_enabled(app):
        return
    document_dir = Path(app.srcdir, docname).parent
    source[0] = _expand_includes(source[0], document_dir, app, ())


def setup(app):
    """Register the MyST include expansion hook."""
    app.connect("source-read", _expand_myst_includes)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
