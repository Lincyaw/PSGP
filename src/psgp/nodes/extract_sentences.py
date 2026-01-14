"""
L1 Sentence Extraction Node

Extracts SENTENCE nodes from PARAGRAPH nodes using sentence segmentation.
Also extracts citations and tracks their source sentences.
"""

import re
import uuid
from typing import Optional

from ..schema.schema import (
    SemanticNode,
    NodeKind,
)

from ..state import (
    PSGPState,
    ParsedSentence,
    ParsedCitation,
    create_range,
)


def generate_node_id(prefix: str) -> str:
    """Generate a unique node ID with prefix."""
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


class SentenceSegmenter:
    """
    Sentence segmentation for academic text.

    Handles common edge cases in scientific writing:
    - Abbreviations (e.g., i.e., e.g., et al., Fig., Eq.)
    - Numbers with decimals
    - Parenthetical citations
    """

    # Common abbreviations that don't end sentences
    ABBREVIATIONS = {
        "e.g",
        "i.e",
        "et al",
        "etc",
        "vs",
        "cf",
        "fig",
        "eq",
        "sec",
        "tab",
        "ref",
        "vol",
        "no",
        "pp",
        "dr",
        "mr",
        "mrs",
        "prof",
        "inc",
        "ltd",
        "approx",
        "dept",
        "est",
        "jan",
        "feb",
        "mar",
        "apr",
        "jun",
        "jul",
        "aug",
        "sep",
        "oct",
        "nov",
        "dec",
    }

    def __init__(self):
        # Pattern for potential sentence boundaries
        self.boundary_pattern = re.compile(
            r"([.!?])"  # Sentence ending punctuation
            r"(?:"
            r"\s+"  # Followed by whitespace
            r'(?=[A-Z"\'\(\[])'  # And starts with capital or quote/paren
            r"|"
            r"$"  # Or end of string
            r")"
        )

        # Pattern to detect abbreviations
        abbrev_pattern = "|".join(re.escape(a) for a in self.ABBREVIATIONS)
        self.abbrev_pattern = re.compile(rf"\b({abbrev_pattern})\.", re.IGNORECASE)

        # Pattern for decimal numbers
        self.decimal_pattern = re.compile(r"\d+\.\d+")

        # Citation pattern
        self.citation_pattern = re.compile(r"\[cite:([^\]]+)\]|\[([^\]]+)\]")

    def segment(self, text: str) -> list[tuple[str, int, int]]:
        """
        Segment text into sentences.

        Returns list of (sentence_text, start_char, end_char) tuples.
        """
        if not text.strip():
            return []

        # Protect abbreviations by replacing periods temporarily
        protected_text = text
        protections = []

        # Protect abbreviations
        for match in self.abbrev_pattern.finditer(text):
            placeholder = f"__ABBREV_{len(protections)}__"
            protections.append((placeholder, match.group(0)))
            protected_text = (
                protected_text[: match.start()]
                + placeholder
                + protected_text[match.end() :]
            )

        # Protect decimal numbers
        for match in self.decimal_pattern.finditer(protected_text):
            placeholder = f"__DECIMAL_{len(protections)}__"
            protections.append((placeholder, match.group(0)))
            protected_text = (
                protected_text[: match.start()]
                + placeholder
                + protected_text[match.end() :]
            )

        # Split on sentence boundaries
        sentences = []
        current_pos = 0

        for match in self.boundary_pattern.finditer(protected_text):
            end_pos = match.end()
            sentence = protected_text[current_pos:end_pos].strip()

            if sentence:
                # Restore protected text
                for placeholder, original in protections:
                    sentence = sentence.replace(placeholder, original)

                # Calculate original positions
                original_start = current_pos
                original_end = end_pos

                sentences.append((sentence, original_start, original_end))

            current_pos = end_pos

        # Handle remaining text
        if current_pos < len(protected_text):
            remaining = protected_text[current_pos:].strip()
            if remaining:
                for placeholder, original in protections:
                    remaining = remaining.replace(placeholder, original)
                sentences.append((remaining, current_pos, len(text)))

        # If no sentences found, treat entire text as one sentence
        if not sentences and text.strip():
            sentences = [(text.strip(), 0, len(text))]

        return sentences

    def extract_citations(self, text: str) -> list[tuple[str, int, int]]:
        """
        Extract citation keys from text.

        Returns list of (cite_key, start_char, end_char) tuples.
        """
        citations = []
        for match in self.citation_pattern.finditer(text):
            cite_key = match.group(1) or match.group(2)
            # Handle multiple citations separated by comma
            for key in cite_key.split(","):
                key = key.strip()
                if key:
                    citations.append((key, match.start(), match.end()))

        return citations


def extract_sentences(state: PSGPState) -> PSGPState:
    """
    LangGraph node: Extract sentences from paragraphs (L1 layer).

    Creates SENTENCE nodes from PARAGRAPH nodes and extracts citations.
    """
    print("  [extract_sentences] Starting L1 sentence extraction...")
    nodes = state["nodes"]
    segmenter = SentenceSegmenter()

    new_nodes: list[SemanticNode] = []
    parsed_sentences: list[ParsedSentence] = []
    parsed_citations: list[ParsedCitation] = []

    # Build paragraph id to node mapping
    paragraph_nodes = [n for n in nodes if n.kind == NodeKind.PARAGRAPH]
    print(f"  [extract_sentences] Processing {len(paragraph_nodes)} paragraphs...")

    for para_node in paragraph_nodes:
        # Segment paragraph into sentences
        sentences = segmenter.segment(para_node.content)

        for idx, (sentence_text, start_char, end_char) in enumerate(sentences):
            # Create sentence node
            sentence_id = generate_node_id("sent")

            # Calculate line positions (approximate - within paragraph)
            para_start_line = int(para_node.location.start.line)
            para_start_char = int(para_node.location.start.character)

            # Create sentence node
            sentence_node = SemanticNode(
                id=sentence_id,
                kind=NodeKind.SENTENCE,
                content=sentence_text,
                entities=[],
                index=float(idx),
                location=create_range(
                    para_start_line,
                    para_start_char + start_char,
                    para_start_line,
                    para_start_char + end_char,
                ),
                metadata=None,
                parent_id=para_node.id,
            )
            new_nodes.append(sentence_node)

            # Track parsed sentence
            parsed_sentences.append(
                ParsedSentence(
                    content=sentence_text,
                    start_line=para_start_line,
                    end_line=para_start_line,
                    start_char=para_start_char + start_char,
                    end_char=para_start_char + end_char,
                    parent_paragraph_id=para_node.id,
                    index=idx,
                )
            )

            # Extract citations from this sentence
            citations = segmenter.extract_citations(sentence_text)
            for cite_key, cite_start, cite_end in citations:
                parsed_citations.append(
                    ParsedCitation(
                        cite_key=cite_key,
                        start_line=para_start_line,
                        end_line=para_start_line,
                        start_char=para_start_char + start_char + cite_start,
                        end_char=para_start_char + start_char + cite_end,
                        source_sentence_id=sentence_id,
                    )
                )

    # Also extract sentences from list items
    list_item_nodes = [n for n in nodes if n.kind == NodeKind.LIST_ITEM]

    for item_node in list_item_nodes:
        sentences = segmenter.segment(item_node.content)

        for idx, (sentence_text, start_char, end_char) in enumerate(sentences):
            sentence_id = generate_node_id("sent")

            item_start_line = int(item_node.location.start.line)
            item_start_char = int(item_node.location.start.character)

            sentence_node = SemanticNode(
                id=sentence_id,
                kind=NodeKind.SENTENCE,
                content=sentence_text,
                entities=[],
                index=float(idx),
                location=create_range(
                    item_start_line,
                    item_start_char + start_char,
                    item_start_line,
                    item_start_char + end_char,
                ),
                metadata=None,
                parent_id=item_node.id,
            )
            new_nodes.append(sentence_node)

            parsed_sentences.append(
                ParsedSentence(
                    content=sentence_text,
                    start_line=item_start_line,
                    end_line=item_start_line,
                    start_char=item_start_char + start_char,
                    end_char=item_start_char + end_char,
                    parent_paragraph_id=item_node.id,
                    index=idx,
                )
            )

            citations = segmenter.extract_citations(sentence_text)
            for cite_key, cite_start, cite_end in citations:
                parsed_citations.append(
                    ParsedCitation(
                        cite_key=cite_key,
                        start_line=item_start_line,
                        end_line=item_start_line,
                        start_char=item_start_char + start_char + cite_start,
                        end_char=item_start_char + start_char + cite_end,
                        source_sentence_id=sentence_id,
                    )
                )

    print(
        f"  [extract_sentences] Extracted {len(parsed_sentences)} sentences, {len(parsed_citations)} citations"
    )
    return {
        **state,
        "nodes": new_nodes,
        "parsed_sentences": parsed_sentences,
        "parsed_citations": parsed_citations,
    }
