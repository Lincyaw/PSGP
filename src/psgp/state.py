"""
LangGraph State Definition for PSGP

Defines the TypedDict state that flows through the LangGraph pipeline,
including support for incremental parsing.
"""

from typing import TypedDict, Optional, Annotated, Any
from enum import Enum
from dataclasses import dataclass, field
import operator

from .schema.schema import (
    SemanticNode,
    SemanticEdge,
    SemanticGraph,
    Range,
    Position,
    NodeKind,
    EdgeCategory,
    EdgeType,
)


class DiffType(str, Enum):
    """Type of change for incremental parsing."""

    ADDED = "ADDED"
    MODIFIED = "MODIFIED"
    DELETED = "DELETED"


@dataclass
class NodeDiff:
    """Represents a diff for incremental updates."""

    diff_type: DiffType
    node_id: str
    old_node: Optional[SemanticNode] = None
    new_node: Optional[SemanticNode] = None


@dataclass
class ParsedSection:
    """Intermediate representation of a parsed section."""

    title: str
    level: int
    content: str
    start_line: int
    end_line: int
    children: list["ParsedSection"] = field(default_factory=list)


@dataclass
class ParsedParagraph:
    """Intermediate representation of a parsed paragraph."""

    content: str
    start_line: int
    end_line: int
    start_char: int
    end_char: int
    parent_section_id: Optional[str] = None


@dataclass
class ParsedSentence:
    """Intermediate representation of a parsed sentence."""

    content: str
    start_line: int
    end_line: int
    start_char: int
    end_char: int
    parent_paragraph_id: Optional[str] = None
    index: int = 0


@dataclass
class ParsedCitation:
    """Intermediate representation of a citation reference."""

    cite_key: str
    start_line: int
    end_line: int
    start_char: int
    end_char: int
    source_sentence_id: Optional[str] = None


def merge_nodes(
    left: list[SemanticNode], right: list[SemanticNode]
) -> list[SemanticNode]:
    """Merge strategy for nodes - append new nodes, update existing ones."""
    left_ids = {n.id: i for i, n in enumerate(left)}
    result = left.copy()
    for node in right:
        if node.id in left_ids:
            result[left_ids[node.id]] = node
        else:
            result.append(node)
    return result


def merge_edges(
    left: list[SemanticEdge], right: list[SemanticEdge]
) -> list[SemanticEdge]:
    """Merge strategy for edges - append new edges, update existing ones."""
    left_ids = {e.id: i for i, e in enumerate(left)}
    result = left.copy()
    for edge in right:
        if edge.id in left_ids:
            result[left_ids[edge.id]] = edge
        else:
            result.append(edge)
    return result


def merge_diffs(left: list[NodeDiff], right: list[NodeDiff]) -> list[NodeDiff]:
    """Merge strategy for diffs - just append."""
    return left + right


class PSGPState(TypedDict):
    """
    The main state object flowing through LangGraph.

    Supports incremental parsing by tracking:
    - Previous version of the graph
    - Current diffs
    - Version number
    """

    # Input
    raw_text: str
    doc_id: str

    # Intermediate parsing results (L0 structure)
    parsed_sections: list[ParsedSection]
    parsed_paragraphs: list[ParsedParagraph]
    parsed_list_items: list[ParsedParagraph]  # Reuse structure

    # Intermediate parsing results (L1 atomic)
    parsed_sentences: list[ParsedSentence]
    parsed_citations: list[ParsedCitation]

    # Output nodes and edges (with merge reducers for incremental updates)
    nodes: Annotated[list[SemanticNode], merge_nodes]
    edges: Annotated[list[SemanticEdge], merge_edges]

    # Incremental parsing support
    previous_text: Optional[str]
    previous_nodes: Optional[list[SemanticNode]]
    diffs: Annotated[list[NodeDiff], merge_diffs]
    version: int

    # Current processing context
    current_section_id: Optional[str]
    current_paragraph_id: Optional[str]

    # LLM configuration (optional)
    llm: Optional[Any]  # langchain BaseChatModel
    use_llm_for_entities: bool
    use_llm_for_edges: bool

    # Error tracking
    errors: list[str]


def create_initial_state(
    raw_text: str,
    doc_id: str,
    previous_text: Optional[str] = None,
    previous_nodes: Optional[list[SemanticNode]] = None,
    version: int = 1,
    llm: Optional[Any] = None,
    use_llm_for_entities: bool = True,
    use_llm_for_edges: bool = True,
) -> PSGPState:
    """Create an initial state for the PSGP pipeline."""
    return PSGPState(
        raw_text=raw_text,
        doc_id=doc_id,
        parsed_sections=[],
        parsed_paragraphs=[],
        parsed_list_items=[],
        parsed_sentences=[],
        parsed_citations=[],
        nodes=[],
        edges=[],
        previous_text=previous_text,
        previous_nodes=previous_nodes,
        diffs=[],
        version=version,
        current_section_id=None,
        current_paragraph_id=None,
        llm=llm,
        use_llm_for_entities=use_llm_for_entities,
        use_llm_for_edges=use_llm_for_edges,
        errors=[],
    )


def create_position(line: int, character: int) -> Position:
    """Helper to create a Position object."""
    return Position(character=float(character), line=float(line))


def create_range(
    start_line: int, start_char: int, end_line: int, end_char: int
) -> Range:
    """Helper to create a Range object."""
    return Range(
        start=create_position(start_line, start_char),
        end=create_position(end_line, end_char),
    )
