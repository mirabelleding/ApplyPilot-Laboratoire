# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "mistune==3.2.1",
#     "beautifulsoup4==4.14.3",
# ]
# ///
"""Build the public documentation website from repository Markdown sources."""

import argparse
import json
import posixpath
import re
import shutil
import sys
from dataclasses import dataclass
from html import escape
from pathlib import Path, PurePosixPath
from string import Template
from urllib.parse import quote, unquote, urlsplit, urlunsplit

import mistune
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
ASSETS = Path(__file__).resolve().parent

REPOSITORY = "https://github.com/mirabelleding/Aptivi-Laboratoire"
REPOSITORY_PATH = urlsplit(REPOSITORY).path.strip("/")
PROJECT_NAME = REPOSITORY_PATH.rsplit("/", 1)[-1]
NAMESPACE = "MI77-LAB"

DOCUMENT_ORDER = (
    "docs/architecture.md",
    "docs/pipeline.md",
    "docs/configuration.md",
    "docs/cli-reference.md",
    "docs/execution.md",
    "docs/persistent-knowledge.md",
    "docs/dense-semantic-retrieval.md",
    "docs/integrations.md",
    "docs/TELEMETRY_ANALYSIS.md",
    "docs/SECURITY.md",
    "docs/CONTRIBUTING.md",
    "docs/CHANGELOG.md",
)

@dataclass
class Heading:
    level: int
    title: str
    anchor: str


@dataclass
class Document:
    source: str
    output: str
    title: str
    headings: list[Heading]
    body: BeautifulSoup


def slug(title: str) -> str:
    """Generate GitHub-style heading anchors."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def parse_document(root: Path, source: str) -> Document:
    markdown = mistune.create_markdown(
        escape=False,
        plugins=["table", "strikethrough", "task_lists", "url", "math"],
    )
    body = BeautifulSoup(
        markdown((root / source).read_text(encoding="utf-8")),
        "html.parser",
    )
    headings = []
    used = {tag["id"] for tag in body.select("[id]")}

    for tag in body.select("h1, h2, h3, h4, h5, h6"):
        title = tag.get_text()
        base = slug(title)
        anchor = base
        suffix = 1

        while anchor in used:
            anchor = f"{base}-{suffix}"
            suffix += 1

        tag["id"] = anchor
        used.add(anchor)
        permalink = body.new_tag("a", attrs={
            "class": "heading-anchor",
            "href": f"#{quote(anchor)}",
            "aria-label": f"Permalink to {title}",
            "title": "Link to this section",
        })
        tag.insert(0, permalink)
        headings.append(Heading(int(tag.name[1]), title, anchor))

    output = (
        "index.html"
        if source == "README.md"
        else str(PurePosixPath(source).with_suffix(".html"))
    )
    title = headings[0].title if headings else Path(source).stem

    return Document(source, output, title, headings, body)


def relative_url(origin: str, destination: str) -> str:
    return quote(posixpath.relpath(
        destination, posixpath.dirname(origin) or ".",
    ))


def rewrite_links(
    document: Document,
    documents: dict[str, Document],
    root: Path,
    revision: str,
) -> list[str]:
    warnings = []

    for tag in document.body.select("a[href], img[src]"):
        attr = "href" if tag.name == "a" else "src"
        original = str(tag[attr])
        url = urlsplit(original)

        if url.scheme or url.netloc:
            continue

        if not url.path:
            if (
                url.fragment
                and not document.body.find(id=unquote(url.fragment))
            ):
                warnings.append(
                    f"{document.source}: missing anchor: {original}"
                )

            continue

        target = posixpath.normpath(
            unquote(url.path).lstrip("/")
            if url.path.startswith("/")
            else posixpath.join(
                posixpath.dirname(document.source), unquote(url.path),
            )
        )

        if target == ".." or target.startswith("../"):
            warnings.append(
                f"{document.source}: outside repository: {original}"
            )

            continue

        if target in documents:
            destination = documents[target]
            path = relative_url(document.output, destination.output)

            if (
                url.fragment
                and not destination.body.find(id=unquote(url.fragment))
            ):
                warnings.append(
                    f"{document.source}: missing anchor: {original}"
                )
        else:
            if not (root / target).exists():
                warnings.append(
                    f"{document.source}: missing target: {original}"
                )

            if tag.name == "img":
                path = (
                    "https://raw.githubusercontent.com/"
                    f"{REPOSITORY_PATH}/{revision}/{quote(target)}"
                )
            else:
                kind = "tree" if (root / target).is_dir() else "blob"
                path = (
                    f"{REPOSITORY}/{kind}/{revision}/{quote(target)}"
                )

        tag[attr] = urlunsplit(("", "", path, url.query, url.fragment))

    return warnings


def outline(headings: list[Heading]) -> str:
    """Render nested heading lists, including skipped heading levels."""
    if not headings:
        return ""

    parts = []
    levels = []

    for heading in headings:
        while levels and heading.level < levels[-1]:
            parts.append("</li></ul>")
            levels.pop()

        if not levels or heading.level > levels[-1]:
            parts.append('<ul class="outline">')
            levels.append(heading.level)
        else:
            parts.append("</li>")

        anchor = escape(quote(heading.anchor), quote=True)
        parts.append(
            f'<li><a href="#{anchor}">{escape(heading.title)}</a>'
        )

    parts.extend("</li></ul>" for _ in levels)

    return "".join(parts)


def navigation(
    current: Document, documents: dict[str, Document]
) -> str:
    parts = []

    for document in documents.values():
        active = current.source == document.source
        href = relative_url(current.output, document.output)
        label = (
            "README"
            if document.source == "README.md"
            else document.title
        )
        headings = document.headings

        if headings and headings[0].level == 1:
            headings = headings[1:]

        icon = ("▾" if active else "▸") if headings else ""
        content = (
            f'<span class="document-icon" aria-hidden="true">'
            f'{icon}</span><span>{escape(label)}</span>'
        )
        parts.append("<li>")

        if active and headings:
            parts.append(
                '<button type="button" '
                'class="document-row selected outline-toggle" '
                'aria-expanded="true" aria-current="page" '
                'aria-controls="active-outline">'
                f'{content}</button>'
                f'<div id="active-outline">{outline(headings)}</div>'
            )
        elif active:
            parts.append(
                '<span class="document-row selected" '
                f'aria-current="page">{content}</span>'
            )
        else:
            parts.append(
                '<a class="document-row" '
                f'href="{escape(href)}">{content}</a>'
            )

        parts.append("</li>")

    return '<ul class="documents">' + "".join(parts) + "</ul>"


def build(root: Path, output: Path, revision: str) -> list[str]:
    discovered = {
        path.relative_to(root).as_posix()
        for path in (root / "docs").rglob("*.md")
        if path.is_file()
    }

    sources = [
        "README.md",
        *(
            source for source in DOCUMENT_ORDER
            if source in discovered
        ),
        *sorted(
            discovered.difference(DOCUMENT_ORDER),
            key=lambda source: (source.casefold(), source),
        ),
    ]
    documents = {
        source: parse_document(root, source) for source in sources
    }
    template = Template(
        (ASSETS / "template.html").read_text(encoding="utf-8")
    )
    warnings = []

    if output.exists() and any(output.iterdir()):
        raise ValueError(f"Output directory must be empty: {output}")

    output.mkdir(parents=True, exist_ok=True)

    for document in documents.values():
        warnings.extend(rewrite_links(document, documents, root, revision))
        destination = output / document.output
        destination.parent.mkdir(parents=True, exist_ok=True)
        page = template.substitute(
            title=escape(document.title),
            project=escape(PROJECT_NAME),
            repository=escape(REPOSITORY),
            namespace=escape(NAMESPACE),
            home=relative_url(document.output, "index.html"),
            css=relative_url(document.output, "style.css"),
            js=relative_url(document.output, "navigation.js"),
            source=escape(
                f"{REPOSITORY}/blob/{revision}/{quote(document.source)}"
            ),
            search=relative_url(document.output, "search.json"),
            navigation=navigation(document, documents),
            content=str(document.body),
        )
        destination.write_text(page, encoding="utf-8")

    for name in ("style.css", "navigation.js"):
        shutil.copyfile(ASSETS / name, output / name)

    index = [
        {
            "title": document.title,
            "url": quote(document.output),
            "text": " ".join(document.body.stripped_strings),
        }
        for document in documents.values()
    ]
    (output / "search.json").write_text(
        json.dumps(index, ensure_ascii=False), encoding="utf-8",
    )
    (output / ".nojekyll").touch()

    return warnings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=ROOT / "build/website",
    )
    parser.add_argument("--revision", default="main")
    args = parser.parse_args()

    for warning in build(ROOT, args.output, args.revision):
        print(f"Warning: {warning}", file=sys.stderr)

    print(f"Documentation generated: {args.output}")


if __name__ == "__main__":
    main()
