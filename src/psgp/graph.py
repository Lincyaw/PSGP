"""
LangGraph Graph Assembly

Assembles the PSGP processing pipeline using LangGraph StateGraph.
"""

from typing import Optional, Literal, Any
from langgraph.graph import StateGraph, END

from .schema.schema import SemanticGraph, SemanticNode, SemanticEdge

from .state import PSGPState, create_initial_state, DiffType, NodeDiff
from .nodes import (
    parse_structure,
    extract_sentences,
    extract_entities,
    build_edges,
)


def compute_diffs(
    previous_nodes: Optional[list[SemanticNode]], current_nodes: list[SemanticNode]
) -> list[NodeDiff]:
    """
    Compute diffs between previous and current nodes for incremental updates.

    This enables the LSP `psgp/graphUpdated` notification.
    """
    if previous_nodes is None:
        # All nodes are new
        return [
            NodeDiff(
                diff_type=DiffType.ADDED,
                node_id=node.id,
                old_node=None,
                new_node=node,
            )
            for node in current_nodes
        ]

    diffs = []
    prev_by_id = {n.id: n for n in previous_nodes}
    curr_by_id = {n.id: n for n in current_nodes}

    # Check for added and modified nodes
    for node_id, node in curr_by_id.items():
        if node_id not in prev_by_id:
            diffs.append(
                NodeDiff(
                    diff_type=DiffType.ADDED,
                    node_id=node_id,
                    old_node=None,
                    new_node=node,
                )
            )
        else:
            old_node = prev_by_id[node_id]
            # Compare content to detect modifications
            if old_node.content != node.content:
                diffs.append(
                    NodeDiff(
                        diff_type=DiffType.MODIFIED,
                        node_id=node_id,
                        old_node=old_node,
                        new_node=node,
                    )
                )

    # Check for deleted nodes
    for node_id, node in prev_by_id.items():
        if node_id not in curr_by_id:
            diffs.append(
                NodeDiff(
                    diff_type=DiffType.DELETED,
                    node_id=node_id,
                    old_node=node,
                    new_node=None,
                )
            )

    return diffs


def finalize_graph(state: PSGPState) -> PSGPState:
    """
    Final node: Compute diffs and prepare final output.
    """
    diffs = compute_diffs(state.get("previous_nodes"), state["nodes"])

    return {
        **state,
        "diffs": diffs,
    }


def build_psgp_graph() -> StateGraph:
    """
    Build the LangGraph StateGraph for PSGP processing.

    Pipeline:
    1. parse_structure - Extract L0 structure (sections, paragraphs, list items)
    2. extract_sentences - Extract L1 sentences from paragraphs
    3. extract_entities - Extract named entities from sentences
    4. build_edges - Build semantic edges between nodes
    5. finalize_graph - Compute diffs for incremental updates

    Returns:
        Compiled StateGraph ready for execution
    """
    # Create the graph with PSGP state
    graph = StateGraph(PSGPState)

    # Add nodes
    graph.add_node("parse_structure", parse_structure)
    graph.add_node("extract_sentences", extract_sentences)
    graph.add_node("extract_entities", extract_entities)
    graph.add_node("build_edges", build_edges)
    graph.add_node("finalize_graph", finalize_graph)

    # Define the flow
    graph.set_entry_point("parse_structure")
    graph.add_edge("parse_structure", "extract_sentences")
    graph.add_edge("extract_sentences", "extract_entities")
    graph.add_edge("extract_entities", "build_edges")
    graph.add_edge("build_edges", "finalize_graph")
    graph.add_edge("finalize_graph", END)

    return graph.compile()


def run_psgp(
    raw_text: str,
    doc_id: str,
    previous_text: Optional[str] = None,
    previous_nodes: Optional[list[SemanticNode]] = None,
    version: int = 1,
    llm: Optional[Any] = None,
    use_llm_for_entities: bool = True,
    use_llm_for_edges: bool = True,
) -> SemanticGraph:
    """
    Run the PSGP pipeline on a document.

    Args:
        raw_text: The LaTeX source text to parse
        doc_id: Unique document identifier
        previous_text: Previous version of the text (for incremental parsing)
        previous_nodes: Previous nodes (for diff computation)
        version: Document version number
        llm: Optional langchain-compatible LLM for entity/edge extraction
        use_llm_for_entities: Whether to use LLM for entity extraction
        use_llm_for_edges: Whether to use LLM for logical edge detection

    Returns:
        SemanticGraph with all nodes and edges
    """
    # Create initial state
    initial_state = create_initial_state(
        raw_text=raw_text,
        doc_id=doc_id,
        previous_text=previous_text,
        previous_nodes=previous_nodes,
        version=version,
        llm=llm,
        use_llm_for_entities=use_llm_for_entities,
        use_llm_for_edges=use_llm_for_edges,
    )

    # Build and run the graph
    graph = build_psgp_graph()
    final_state = graph.invoke(initial_state)

    # Convert to SemanticGraph
    return SemanticGraph(
        doc_id=doc_id,
        version=float(version),
        nodes=final_state["nodes"],
        edges=final_state["edges"],
        review_comments=None,  # Could be populated by a validation step
    )


def run_psgp_incremental(
    raw_text: str,
    doc_id: str,
    previous_graph: SemanticGraph,
) -> tuple[SemanticGraph, list[NodeDiff]]:
    """
    Run incremental PSGP parsing.

    Compares with previous graph to compute minimal diffs.

    Args:
        raw_text: The new LaTeX source text
        doc_id: Document identifier
        previous_graph: The previous SemanticGraph

    Returns:
        Tuple of (new SemanticGraph, list of NodeDiff)
    """
    initial_state = create_initial_state(
        raw_text=raw_text,
        doc_id=doc_id,
        previous_text=None,  # Could store previous text for smarter diffing
        previous_nodes=previous_graph.nodes,
        version=int(previous_graph.version) + 1,
    )

    graph = build_psgp_graph()
    final_state = graph.invoke(initial_state)

    new_graph = SemanticGraph(
        doc_id=doc_id,
        version=float(int(previous_graph.version) + 1),
        nodes=final_state["nodes"],
        edges=final_state["edges"],
        review_comments=None,
    )

    return new_graph, final_state["diffs"]
