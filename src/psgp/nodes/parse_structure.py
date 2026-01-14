"""
L0 Structure Parsing Node

Parses LaTeX document structure using pylatexenc to extract:
- SECTION nodes
- PARAGRAPH nodes
- LIST_ITEM nodes
"""

import re
import uuid
from typing import Optional
from dataclasses import field

from pylatexenc.latexwalker import (
    LatexWalker,
    LatexNode,
    LatexGroupNode,
    LatexMacroNode,
    LatexEnvironmentNode,
    LatexCharsNode,
    LatexCommentNode,
    LatexMathNode,
    LatexSpecialsNode,
)

from ..schema.schema import (
    SemanticNode,
    NodeKind,
    Metadata,
    NodeMetadataKind,
    Entity,
)

from ..state import (
    PSGPState,
    ParsedSection,
    ParsedParagraph,
    create_range,
)


def generate_node_id(prefix: str) -> str:
    """Generate a unique node ID with prefix."""
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def extract_text_from_nodes(nodes: list[LatexNode]) -> str:
    """Recursively extract plain text from LaTeX nodes."""
    text_parts = []
    for node in nodes:
        if isinstance(node, LatexCharsNode):
            text_parts.append(node.chars)
        elif isinstance(node, LatexGroupNode):
            if node.nodelist:
                text_parts.append(extract_text_from_nodes(node.nodelist))
        elif isinstance(node, LatexMacroNode):
            # Handle common macros
            if node.macroname in ("textbf", "textit", "emph", "underline"):
                if node.nodeargd and node.nodeargd.argnlist:
                    for arg in node.nodeargd.argnlist:
                        if arg and hasattr(arg, "nodelist") and arg.nodelist:
                            text_parts.append(extract_text_from_nodes(arg.nodelist))
            elif node.macroname == "cite":
                # Keep citation as placeholder
                if node.nodeargd and node.nodeargd.argnlist:
                    for arg in node.nodeargd.argnlist:
                        if arg and hasattr(arg, "nodelist") and arg.nodelist:
                            cite_text = extract_text_from_nodes(arg.nodelist)
                            text_parts.append(f"[{cite_text}]")
            elif node.macroname in ("ref", "eqref", "label"):
                pass  # Skip references
            else:
                # Try to extract text from macro arguments
                if node.nodeargd and node.nodeargd.argnlist:
                    for arg in node.nodeargd.argnlist:
                        if arg and hasattr(arg, "nodelist") and arg.nodelist:
                            text_parts.append(extract_text_from_nodes(arg.nodelist))
        elif isinstance(node, LatexEnvironmentNode):
            if node.nodelist:
                text_parts.append(extract_text_from_nodes(node.nodelist))
        elif isinstance(node, LatexMathNode):
            # Keep math as-is
            text_parts.append(
                f"${node.latex}$"
                if node.displaytype == "inline"
                else f"$${node.latex}$$"
            )

    return "".join(text_parts)


def get_section_level(macro_name: str) -> int:
    """Get the level of a section macro."""
    levels = {
        "part": 0,
        "chapter": 1,
        "section": 2,
        "subsection": 3,
        "subsubsection": 4,
        "paragraph": 5,
        "subparagraph": 6,
    }
    return levels.get(macro_name, 2)


def pos_to_line_char(latex_text: str, pos: int) -> tuple[int, int]:
    """Convert absolute position to (line, character) tuple."""
    lines = latex_text[:pos].split("\n")
    line = len(lines)
    char = len(lines[-1]) if lines else 0
    return line, char


class LatexStructureParser:
    """Parser for LaTeX document structure."""

    def __init__(self, latex_text: str):
        self.latex_text = latex_text
        self.walker = LatexWalker(latex_text)
        self.sections: list[ParsedSection] = []
        self.paragraphs: list[ParsedParagraph] = []
        self.list_items: list[ParsedParagraph] = []
        self.current_section: Optional[ParsedSection] = None

    def parse(
        self,
    ) -> tuple[list[ParsedSection], list[ParsedParagraph], list[ParsedParagraph]]:
        """Parse the LaTeX document and extract structure."""
        try:
            nodes, pos, length = self.walker.get_latex_nodes()
            self._process_nodes(nodes)
        except Exception as e:
            # Fallback: simple regex-based parsing
            self._parse_with_regex()

        return self.sections, self.paragraphs, self.list_items

    def _process_nodes(
        self, nodes: list[LatexNode], parent_section_id: Optional[str] = None
    ):
        """Recursively process LaTeX nodes."""
        current_paragraph_text = []
        paragraph_start_pos = None

        for node in nodes:
            if isinstance(node, LatexMacroNode):
                # Check for section commands
                if node.macroname in (
                    "section",
                    "subsection",
                    "subsubsection",
                    "chapter",
                    "part",
                ):
                    # Flush current paragraph
                    if current_paragraph_text:
                        self._add_paragraph(
                            "".join(current_paragraph_text).strip(),
                            paragraph_start_pos or node.pos,
                            node.pos,
                            parent_section_id,
                        )
                        current_paragraph_text = []
                        paragraph_start_pos = None

                    # Extract section title
                    title = ""
                    if node.nodeargd and node.nodeargd.argnlist:
                        for arg in node.nodeargd.argnlist:
                            if arg and hasattr(arg, "nodelist") and arg.nodelist:
                                title = extract_text_from_nodes(arg.nodelist)
                                break

                    start_line, start_char = pos_to_line_char(self.latex_text, node.pos)
                    end_pos = (
                        node.pos + node.len if node.len else node.pos + len(title) + 20
                    )
                    end_line, end_char = pos_to_line_char(self.latex_text, end_pos)

                    section = ParsedSection(
                        title=title,
                        level=get_section_level(node.macroname),
                        content="",  # Will be filled later
                        start_line=start_line,
                        end_line=end_line,
                    )
                    self.sections.append(section)
                    self.current_section = section
                    parent_section_id = f"section-{len(self.sections) - 1}"

                else:
                    # Other macros - extract text
                    if paragraph_start_pos is None:
                        paragraph_start_pos = node.pos

                    if node.macroname == "item":
                        # List item
                        if current_paragraph_text:
                            self._add_paragraph(
                                "".join(current_paragraph_text).strip(),
                                paragraph_start_pos,
                                node.pos,
                                parent_section_id,
                            )
                            current_paragraph_text = []

                        # Extract item content
                        item_text = ""
                        if node.nodeargd and node.nodeargd.argnlist:
                            for arg in node.nodeargd.argnlist:
                                if arg and hasattr(arg, "nodelist") and arg.nodelist:
                                    item_text = extract_text_from_nodes(arg.nodelist)

                        start_line, start_char = pos_to_line_char(
                            self.latex_text, node.pos
                        )
                        end_pos = node.pos + (node.len or 10)
                        end_line, end_char = pos_to_line_char(self.latex_text, end_pos)

                        self.list_items.append(
                            ParsedParagraph(
                                content=item_text,
                                start_line=start_line,
                                end_line=end_line,
                                start_char=start_char,
                                end_char=end_char,
                                parent_section_id=parent_section_id,
                            )
                        )
                        paragraph_start_pos = end_pos
                    else:
                        text = extract_text_from_nodes([node])
                        current_paragraph_text.append(text)

            elif isinstance(node, LatexCharsNode):
                if paragraph_start_pos is None:
                    paragraph_start_pos = node.pos

                # Check for paragraph breaks (double newline)
                text = node.chars
                if "\n\n" in text:
                    parts = text.split("\n\n")
                    for i, part in enumerate(parts):
                        if part.strip():
                            current_paragraph_text.append(part)

                        if i < len(parts) - 1 and current_paragraph_text:
                            self._add_paragraph(
                                "".join(current_paragraph_text).strip(),
                                paragraph_start_pos,
                                node.pos + text.index("\n\n"),
                                parent_section_id,
                            )
                            current_paragraph_text = []
                            paragraph_start_pos = None
                else:
                    current_paragraph_text.append(text)

            elif isinstance(node, LatexGroupNode):
                if node.nodelist:
                    if paragraph_start_pos is None:
                        paragraph_start_pos = node.pos
                    text = extract_text_from_nodes(node.nodelist)
                    current_paragraph_text.append(text)

            elif isinstance(node, LatexEnvironmentNode):
                # Flush current paragraph before environment
                if current_paragraph_text:
                    self._add_paragraph(
                        "".join(current_paragraph_text).strip(),
                        paragraph_start_pos or node.pos,
                        node.pos,
                        parent_section_id,
                    )
                    current_paragraph_text = []
                    paragraph_start_pos = None

                if (
                    node.environmentname == "itemize"
                    or node.environmentname == "enumerate"
                ):
                    # Process list items
                    if node.nodelist:
                        self._process_nodes(node.nodelist, parent_section_id)
                elif node.nodelist:
                    # Other environments - extract content as paragraph
                    text = extract_text_from_nodes(node.nodelist)
                    if text.strip():
                        start_line, start_char = pos_to_line_char(
                            self.latex_text, node.pos
                        )
                        end_pos = node.pos + (node.len or len(text))
                        end_line, end_char = pos_to_line_char(self.latex_text, end_pos)

                        self.paragraphs.append(
                            ParsedParagraph(
                                content=text.strip(),
                                start_line=start_line,
                                end_line=end_line,
                                start_char=start_char,
                                end_char=end_char,
                                parent_section_id=parent_section_id,
                            )
                        )

            elif isinstance(node, LatexMathNode):
                if paragraph_start_pos is None:
                    paragraph_start_pos = node.pos
                if node.displaytype == "inline":
                    current_paragraph_text.append(f"${node.latex}$")
                else:
                    current_paragraph_text.append(f"$${node.latex}$$")

        # Flush remaining paragraph
        if current_paragraph_text:
            content = "".join(current_paragraph_text).strip()
            if content:
                end_pos = (
                    nodes[-1].pos + (nodes[-1].len or 0)
                    if nodes
                    else len(self.latex_text)
                )
                self._add_paragraph(
                    content, paragraph_start_pos or 0, end_pos, parent_section_id
                )

    def _add_paragraph(
        self,
        content: str,
        start_pos: int,
        end_pos: int,
        parent_section_id: Optional[str],
    ):
        """Add a paragraph to the list."""
        if not content.strip():
            return

        start_line, start_char = pos_to_line_char(self.latex_text, start_pos)
        end_line, end_char = pos_to_line_char(self.latex_text, end_pos)

        self.paragraphs.append(
            ParsedParagraph(
                content=content,
                start_line=start_line,
                end_line=end_line,
                start_char=start_char,
                end_char=end_char,
                parent_section_id=parent_section_id,
            )
        )

    def _parse_with_regex(self):
        """Fallback regex-based parsing for simple cases."""
        lines = self.latex_text.split("\n")

        # Find sections
        section_pattern = re.compile(r"\\(section|subsection|subsubsection)\{([^}]+)\}")

        current_section_id = None
        current_para_lines = []
        para_start_line = 1

        for line_num, line in enumerate(lines, 1):
            section_match = section_pattern.search(line)

            if section_match:
                # Flush current paragraph
                if current_para_lines:
                    content = " ".join(current_para_lines).strip()
                    if content:
                        self.paragraphs.append(
                            ParsedParagraph(
                                content=content,
                                start_line=para_start_line,
                                end_line=line_num - 1,
                                start_char=0,
                                end_char=len(current_para_lines[-1])
                                if current_para_lines
                                else 0,
                                parent_section_id=current_section_id,
                            )
                        )
                    current_para_lines = []

                # Add section
                section_type = section_match.group(1)
                section_title = section_match.group(2)
                self.sections.append(
                    ParsedSection(
                        title=section_title,
                        level=get_section_level(section_type),
                        content="",
                        start_line=line_num,
                        end_line=line_num,
                    )
                )
                current_section_id = f"section-{len(self.sections) - 1}"
                para_start_line = line_num + 1

            elif line.strip() == "":
                # Paragraph break
                if current_para_lines:
                    content = " ".join(current_para_lines).strip()
                    if content:
                        self.paragraphs.append(
                            ParsedParagraph(
                                content=content,
                                start_line=para_start_line,
                                end_line=line_num - 1,
                                start_char=0,
                                end_char=len(current_para_lines[-1])
                                if current_para_lines
                                else 0,
                                parent_section_id=current_section_id,
                            )
                        )
                    current_para_lines = []
                    para_start_line = line_num + 1
            else:
                if not current_para_lines:
                    para_start_line = line_num
                # Clean line
                cleaned = re.sub(r"\\cite\{[^}]+\}", "[cite]", line)
                cleaned = re.sub(r"\\textbf\{([^}]+)\}", r"\1", cleaned)
                cleaned = re.sub(r"\\textit\{([^}]+)\}", r"\1", cleaned)
                cleaned = re.sub(r"\\emph\{([^}]+)\}", r"\1", cleaned)
                cleaned = re.sub(r"~", " ", cleaned)
                current_para_lines.append(cleaned.strip())

        # Flush final paragraph
        if current_para_lines:
            content = " ".join(current_para_lines).strip()
            if content:
                self.paragraphs.append(
                    ParsedParagraph(
                        content=content,
                        start_line=para_start_line,
                        end_line=len(lines),
                        start_char=0,
                        end_char=len(current_para_lines[-1])
                        if current_para_lines
                        else 0,
                        parent_section_id=current_section_id,
                    )
                )


def parse_structure(state: PSGPState) -> PSGPState:
    """
    LangGraph node: Parse document structure (L0 layer).

    Extracts SECTION, PARAGRAPH, and LIST_ITEM nodes from LaTeX.
    """
    print("  [parse_structure] Starting L0 structure parsing...")
    latex_text = state["raw_text"]
    doc_id = state["doc_id"]

    # Parse structure
    parser = LatexStructureParser(latex_text)
    sections, paragraphs, list_items = parser.parse()
    print(
        f"  [parse_structure] Found {len(sections)} sections, {len(paragraphs)} paragraphs, {len(list_items)} list items"
    )

    # Convert to SemanticNodes
    nodes: list[SemanticNode] = []
    section_id_map: dict[int, str] = {}

    # Create Section nodes
    for i, section in enumerate(sections):
        node_id = generate_node_id("section")
        section_id_map[i] = node_id

        nodes.append(
            SemanticNode(
                id=node_id,
                kind=NodeKind.SECTION,
                content=section.title,
                entities=[],
                index=float(i),
                location=create_range(section.start_line, 0, section.end_line, 0),
                metadata=Metadata(
                    kind=NodeMetadataKind.SECTION,
                    level=float(section.level),
                    title=section.title,
                    authors=None,
                    year=None,
                    caption_id=None,
                    url=None,
                ),
                parent_id=None,
            )
        )

    # Create Paragraph nodes
    for i, para in enumerate(paragraphs):
        node_id = generate_node_id("para")
        parent_id = None

        # Link to parent section
        if para.parent_section_id and para.parent_section_id.startswith("section-"):
            section_idx = int(para.parent_section_id.split("-")[1])
            if section_idx in section_id_map:
                parent_id = section_id_map[section_idx]

        nodes.append(
            SemanticNode(
                id=node_id,
                kind=NodeKind.PARAGRAPH,
                content=para.content,
                entities=[],
                index=float(i),
                location=create_range(
                    para.start_line, para.start_char, para.end_line, para.end_char
                ),
                metadata=None,
                parent_id=parent_id,
            )
        )

    # Create List Item nodes
    for i, item in enumerate(list_items):
        node_id = generate_node_id("list-item")
        parent_id = None

        if item.parent_section_id and item.parent_section_id.startswith("section-"):
            section_idx = int(item.parent_section_id.split("-")[1])
            if section_idx in section_id_map:
                parent_id = section_id_map[section_idx]

        nodes.append(
            SemanticNode(
                id=node_id,
                kind=NodeKind.LIST_ITEM,
                content=item.content,
                entities=[],
                index=float(i),
                location=create_range(
                    item.start_line, item.start_char, item.end_line, item.end_char
                ),
                metadata=None,
                parent_id=parent_id,
            )
        )

    return {
        **state,
        "parsed_sections": sections,
        "parsed_paragraphs": paragraphs,
        "parsed_list_items": list_items,
        "nodes": nodes,
    }
