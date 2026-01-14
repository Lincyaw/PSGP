"""
Edge Building Node

Builds semantic edges between nodes:
1. CITES edges from citation references
2. RHETORICAL edges from discourse connectives
3. LOGICAL edges from argument structure (LLM-based)
4. FOLLOWS edges for sequential sentences
"""

import re
import json
import uuid
from typing import Optional
from dataclasses import dataclass

from ..schema.schema import (
    SemanticNode,
    SemanticEdge,
    NodeKind,
    EdgeCategory,
    EdgeType,
    Strength,
)

from ..state import (
    PSGPState,
    ParsedCitation,
    create_range,
)


def generate_edge_id(prefix: str) -> str:
    """Generate a unique edge ID."""
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


# Discourse connectives mapped to edge types
RHETORICAL_CONNECTIVES = {
    # CONTRASTS
    EdgeType.CONTRASTS: [
        r"\b(however|but|yet|nevertheless|nonetheless|on the other hand|"
        r"in contrast|conversely|whereas|while|although|though)\b"
    ],
    # CONCESSION
    EdgeType.CONCESSION: [
        r"\b(although|though|even though|despite|in spite of|"
        r"admittedly|granted|while it is true)\b"
    ],
    # ELABORATES
    EdgeType.ELABORATES: [
        r"\b(specifically|in particular|particularly|namely|that is|"
        r"i\.e\.|for instance|for example|e\.g\.|more specifically|"
        r"in other words|to be specific)\b"
    ],
    # FOLLOWS (sequential)
    EdgeType.FOLLOWS: [
        r"\b(then|next|subsequently|afterwards|following this|"
        r"after that|first|second|third|finally|lastly|furthermore|"
        r"moreover|additionally|also|in addition)\b"
    ],
    # SUMMARIZES
    EdgeType.SUMMARIZES: [
        r"\b(therefore|thus|hence|consequently|as a result|"
        r"in conclusion|to summarize|in summary|overall|"
        r"to sum up|in short)\b"
    ],
    # CAUSES
    EdgeType.CAUSES: [
        r"\b(because|since|as|due to|owing to|for this reason|"
        r"as a consequence|leads to|results in)\b"
    ],
    # CONDITIONAL
    EdgeType.CONDITIONAL: [
        r"\b(if|when|unless|provided that|given that|assuming|"
        r"in case|supposing)\b"
    ],
}


@dataclass
class ConnectiveMatch:
    """Represents a matched discourse connective."""

    edge_type: EdgeType
    connective: str
    position: int


class DiscourseAnalyzer:
    """
    Analyzes discourse structure to identify rhetorical relations.
    """

    def __init__(self):
        self.patterns = {}
        for edge_type, patterns in RHETORICAL_CONNECTIVES.items():
            self.patterns[edge_type] = [re.compile(p, re.IGNORECASE) for p in patterns]

    def find_connectives(self, text: str) -> list[ConnectiveMatch]:
        """Find discourse connectives in text."""
        matches = []

        for edge_type, patterns in self.patterns.items():
            for pattern in patterns:
                for match in pattern.finditer(text):
                    # Only consider connectives at sentence start or after comma
                    pos = match.start()
                    if pos == 0 or (pos > 0 and text[pos - 1] in " ,;"):
                        matches.append(
                            ConnectiveMatch(
                                edge_type=edge_type,
                                connective=match.group(0),
                                position=pos,
                            )
                        )

        return matches

    def get_primary_relation(self, text: str) -> Optional[tuple[EdgeType, str]]:
        """
        Get the primary rhetorical relation for a sentence.

        Returns the first connective found (typically at sentence start).
        """
        matches = self.find_connectives(text)
        if matches:
            # Sort by position, prefer sentence-initial connectives
            matches.sort(key=lambda m: m.position)
            first = matches[0]
            # Only use if near sentence start
            if first.position < 20:
                return (first.edge_type, first.connective)
        return None


class CitationEdgeBuilder:
    """Builds CITES edges from parsed citations."""

    def build(
        self, citations: list[ParsedCitation], nodes: list[SemanticNode]
    ) -> list[SemanticEdge]:
        """
        Build CITES edges from citations.

        Note: In a full implementation, this would link to BIB_ENTRY nodes.
        For now, we create placeholder target nodes or skip if not found.
        """
        edges = []

        # Build node ID lookup
        sentence_nodes = {n.id: n for n in nodes if n.kind == NodeKind.SENTENCE}

        for citation in citations:
            if citation.source_sentence_id not in sentence_nodes:
                continue

            source_node = sentence_nodes[citation.source_sentence_id]

            # Create edge to a synthetic BIB_ENTRY node
            # In production, this would match against actual bibliography
            bib_node_id = f"bib-{citation.cite_key}"

            edge = SemanticEdge(
                id=generate_edge_id("cites"),
                source_id=citation.source_sentence_id,
                target_id=bib_node_id,
                source_range=create_range(
                    citation.start_line,
                    citation.start_char,
                    citation.end_line,
                    citation.end_char,
                ),
                target_range=None,
                category=EdgeCategory.REFERENCE,
                relation_type=EdgeType.CITES,
                connective_word=None,
                confidence=1.0,  # Citations are deterministic
                strength=Strength.STRONG,
            )
            edges.append(edge)

        return edges


class RhetoricalEdgeBuilder:
    """Builds RHETORICAL edges from discourse connectives."""

    def __init__(self):
        self.analyzer = DiscourseAnalyzer()

    def build(self, nodes: list[SemanticNode]) -> list[SemanticEdge]:
        """
        Build rhetorical edges between consecutive sentences.
        """
        edges = []

        # Group sentences by parent
        sentences_by_parent: dict[str, list[SemanticNode]] = {}
        for node in nodes:
            if node.kind == NodeKind.SENTENCE and node.parent_id:
                if node.parent_id not in sentences_by_parent:
                    sentences_by_parent[node.parent_id] = []
                sentences_by_parent[node.parent_id].append(node)

        # Sort sentences within each parent by index
        for parent_id in sentences_by_parent:
            sentences_by_parent[parent_id].sort(key=lambda n: n.index)

        # Build edges between consecutive sentences
        for parent_id, sentences in sentences_by_parent.items():
            for i in range(1, len(sentences)):
                current = sentences[i]
                previous = sentences[i - 1]

                # Check for discourse connective
                relation = self.analyzer.get_primary_relation(current.content)

                if relation:
                    edge_type, connective = relation
                    category = EdgeCategory.RHETORICAL
                    confidence = 0.85
                else:
                    # Default to FOLLOWS for consecutive sentences
                    edge_type = EdgeType.FOLLOWS
                    connective = None
                    category = EdgeCategory.RHETORICAL
                    confidence = 0.5

                edge = SemanticEdge(
                    id=generate_edge_id("rhetorical"),
                    source_id=current.id,
                    target_id=previous.id,
                    source_range=None,
                    target_range=None,
                    category=category,
                    relation_type=edge_type,
                    connective_word=connective,
                    confidence=confidence,
                    strength=Strength.MODERATE if connective else Strength.WEAK,
                )
                edges.append(edge)

        return edges


class LogicalEdgeBuilder:
    """
    Builds LOGICAL edges using argument analysis.

    This is a placeholder for LLM-based argument mining.
    In production, this would use a language model to identify:
    - SUPPORTS: Evidence -> Claim
    - MOTIVATES: Problem -> Method
    - VALIDATES: Data -> Claim
    - etc.
    """

    ARGUMENT_PROMPT = """Analyze the logical relationship between these two sentences from an academic paper.

Sentence A: {sentence_a}
Sentence B: {sentence_b}

Possible relationships (from A to B):
- SUPPORTS: A provides evidence for B
- EXEMPLIFIES: A is an example of B
- MOTIVATES: A (problem) motivates B (solution)
- ADDRESSES: A (solution) addresses B (problem)
- VALIDATES: A (data/result) validates B (claim)
- CONTRADICTS: A contradicts or negates B
- NONE: No clear logical relationship

Return JSON: {{"relation": "RELATION_TYPE", "confidence": 0.0-1.0, "explanation": "brief reason"}}
Only return the JSON, no other text."""

    def __init__(self, llm=None):
        self.llm = llm

    def build(self, nodes: list[SemanticNode]) -> list[SemanticEdge]:
        """
        Build logical edges between related sentences.

        Without LLM, returns empty list. With LLM, analyzes sentence pairs.
        """
        if self.llm is None:
            # Return empty - logical edges require LLM
            return []

        edges = []
        sentences = [n for n in nodes if n.kind == NodeKind.SENTENCE]

        # Analyze pairs within same parent (simplified approach)
        sentences_by_parent: dict[str, list[SemanticNode]] = {}
        for node in sentences:
            if node.parent_id:
                if node.parent_id not in sentences_by_parent:
                    sentences_by_parent[node.parent_id] = []
                sentences_by_parent[node.parent_id].append(node)

        for parent_id, sents in sentences_by_parent.items():
            sents.sort(key=lambda n: n.index)

            # Analyze consecutive pairs
            for i in range(len(sents) - 1):
                try:
                    edge = self._analyze_pair(sents[i], sents[i + 1])
                    if edge:
                        edges.append(edge)
                except Exception:
                    continue

        return edges

    def _analyze_pair(
        self, sent_a: SemanticNode, sent_b: SemanticNode
    ) -> Optional[SemanticEdge]:
        """Analyze a pair of sentences for logical relationship."""
        prompt = self.ARGUMENT_PROMPT.format(
            sentence_a=sent_a.content,
            sentence_b=sent_b.content,
        )

        try:
            response = self.llm.invoke(prompt)
            content = (
                response.content if hasattr(response, "content") else str(response)
            )

            # Parse JSON response
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if not json_match:
                return None

            result = json.loads(json_match.group(0))

            relation_str = result.get("relation", "NONE").upper()
            if relation_str == "NONE":
                return None

            try:
                edge_type = EdgeType[relation_str]
            except KeyError:
                return None

            confidence = float(result.get("confidence", 0.5))
            if confidence < 0.5:
                return None

            return SemanticEdge(
                id=generate_edge_id("logical"),
                source_id=sent_a.id,
                target_id=sent_b.id,
                source_range=None,
                target_range=None,
                category=EdgeCategory.LOGICAL,
                relation_type=edge_type,
                connective_word=None,
                confidence=confidence,
                strength=Strength.STRONG if confidence > 0.8 else Strength.MODERATE,
            )

        except Exception:
            return None


def build_edges(state: PSGPState) -> PSGPState:
    """
    LangGraph node: Build semantic edges between nodes.

    Creates:
    - CITES edges from citations
    - RHETORICAL edges from discourse connectives
    - LOGICAL edges from argument analysis (if LLM available)
    """
    print("  [build_edges] Starting edge construction...")
    nodes = state["nodes"]
    citations = state["parsed_citations"]
    llm = state.get("llm")
    use_llm = state.get("use_llm_for_edges", True)

    all_edges: list[SemanticEdge] = []

    # Build citation edges
    citation_builder = CitationEdgeBuilder()
    cite_edges = citation_builder.build(citations, nodes)
    all_edges.extend(cite_edges)
    print(f"  [build_edges] Built {len(cite_edges)} CITES edges")

    # Build rhetorical edges
    rhetorical_builder = RhetoricalEdgeBuilder()
    rhetorical_edges = rhetorical_builder.build(nodes)
    all_edges.extend(rhetorical_edges)
    print(f"  [build_edges] Built {len(rhetorical_edges)} RHETORICAL edges")

    # Build logical edges (requires LLM)
    if llm is not None and use_llm:
        print("  [build_edges] Building LOGICAL edges with LLM...")
        logical_builder = LogicalEdgeBuilder(llm=llm)
        logical_edges = logical_builder.build(nodes)
        all_edges.extend(logical_edges)
        print(f"  [build_edges] Built {len(logical_edges)} LOGICAL edges")
    else:
        print("  [build_edges] Skipping LOGICAL edges (no LLM)")

    print(f"  [build_edges] Total edges: {len(all_edges)}")
    return {
        **state,
        "edges": all_edges,
    }
