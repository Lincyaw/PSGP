"""
Entity Extraction Node

Uses LLM to extract named entities from sentences:
- METHOD: Research methods, algorithms, models
- METRIC: Evaluation metrics
- VARIABLE: Mathematical variables
- DATASET: Datasets used
- TASK: Research tasks
- BASELINE: Baseline methods for comparison
- OTHER: Other notable entities
"""

import re
import json
import uuid
from typing import Optional

from ..schema.schema import (
    SemanticNode,
    NodeKind,
    Entity,
    Label,
    Range,
)

from ..state import (
    PSGPState,
    create_range,
)


def generate_entity_id(prefix: str) -> str:
    """Generate a unique entity reference ID."""
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


# Common patterns for entity extraction (rule-based fallback)
ENTITY_PATTERNS = {
    Label.METHOD: [
        r"\b([A-Z][a-zA-Z]*(?:RCA|Net|GAN|BERT|GPT|LLM|CNN|RNN|LSTM|GRU|Transformer))\b",
        r"\b([A-Z][a-z]+(?:[A-Z][a-z]+)+)\b",  # CamelCase names
        r"\b((?:our|the|this|proposed)\s+(?:method|approach|framework|model|algorithm|system))\b",
    ],
    Label.METRIC: [
        r"\b(accuracy|precision|recall|F1(?:-score)?|AUC|ROC|BLEU|ROUGE|Top@\d+|MTTR|SLI[s]?)\b",
        r"\b((?:mean|average)\s+(?:time|score|error|loss))\b",
    ],
    Label.DATASET: [
        r"\b(TrainTicket|ImageNet|MNIST|CIFAR-?\d*|GLUE|SQuAD|CoNLL|WikiText)\b",
        r"\b([A-Z][a-zA-Z]*(?:Dataset|Benchmark|Corpus))\b",
    ],
    Label.TASK: [
        r"\b(Root Cause Analysis|RCA|NER|NLP|classification|detection|segmentation|prediction)\b",
        r"\b((?:fault|failure|anomaly)\s+(?:detection|diagnosis|localization))\b",
    ],
    Label.VARIABLE: [
        r"\$([a-zA-Z](?:_\{?[a-zA-Z0-9]+\}?)?)\$",  # Math variables
    ],
    Label.BASELINE: [
        r"\b(SOTA|state-of-the-art|baseline[s]?)\b",
    ],
}


class RuleBasedEntityExtractor:
    """
    Rule-based entity extractor using regex patterns.
    Used as fallback when LLM is not available.
    """

    def __init__(self):
        self.compiled_patterns = {}
        for label, patterns in ENTITY_PATTERNS.items():
            self.compiled_patterns[label] = [
                re.compile(p, re.IGNORECASE) for p in patterns
            ]

    def extract(
        self, text: str, base_line: int = 1, base_char: int = 0
    ) -> list[Entity]:
        """Extract entities from text using regex patterns."""
        entities = []
        seen_spans = set()  # Avoid duplicate spans

        for label, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                for match in pattern.finditer(text):
                    span = (match.start(), match.end())
                    if span in seen_spans:
                        continue
                    seen_spans.add(span)

                    entity_text = match.group(1) if match.lastindex else match.group(0)

                    # Skip very short or common words
                    if len(entity_text) < 2:
                        continue
                    if entity_text.lower() in {"the", "a", "an", "our", "this", "that"}:
                        continue

                    entities.append(
                        Entity(
                            text=entity_text,
                            label=label,
                            range=create_range(
                                base_line,
                                base_char + match.start(),
                                base_line,
                                base_char + match.end(),
                            ),
                            ref_id=generate_entity_id("entity"),
                        )
                    )

        return entities


class LLMEntityExtractor:
    """
    LLM-based entity extractor.

    Uses a language model to extract entities with context understanding.
    Supports batch extraction for efficiency.
    """

    EXTRACTION_PROMPT = """Extract named entities from the following academic text.
    
Categories:
- METHOD: Research methods, algorithms, models, frameworks
- METRIC: Evaluation metrics and measurements  
- DATASET: Datasets and benchmarks
- TASK: Research tasks and problems
- VARIABLE: Mathematical or technical variables
- BASELINE: Baseline methods for comparison
- OTHER: Other notable technical terms

Text: {text}

Return a JSON array of entities with format:
[{{"text": "entity text", "label": "CATEGORY", "start": start_char, "end": end_char}}]

Only return the JSON array, no other text."""

    BATCH_EXTRACTION_PROMPT = """Extract named entities from the following sentences.

Categories: METHOD, METRIC, DATASET, TASK, VARIABLE, BASELINE, OTHER

{sentences}

Return JSON: {{"node_id": [{{"text": "...", "label": "CATEGORY"}}], ...}}"""

    def __init__(self, llm=None, batch_size: int = 10):
        """
        Initialize with optional LLM.

        Args:
            llm: A langchain-compatible LLM instance
            batch_size: Number of sentences to process in one LLM call
        """
        self.llm = llm
        self.batch_size = batch_size
        self.fallback = RuleBasedEntityExtractor()

    def extract(
        self, text: str, base_line: int = 1, base_char: int = 0
    ) -> list[Entity]:
        """Extract entities from a single text using LLM or fallback to rules."""
        if self.llm is None:
            return self.fallback.extract(text, base_line, base_char)

        try:
            prompt = self.EXTRACTION_PROMPT.format(text=text)
            response = self.llm.invoke(prompt)

            # Parse response
            content = (
                response.content if hasattr(response, "content") else str(response)
            )

            # Extract JSON from response
            json_match = re.search(r"\[.*\]", content, re.DOTALL)
            if not json_match:
                return self.fallback.extract(text, base_line, base_char)

            entity_dicts = json.loads(json_match.group(0))

            entities = []
            for ed in entity_dicts:
                try:
                    label = Label[ed["label"].upper()]
                except (KeyError, ValueError):
                    label = Label.OTHER

                entities.append(
                    Entity(
                        text=ed["text"],
                        label=label,
                        range=create_range(
                            base_line,
                            base_char + ed.get("start", 0),
                            base_line,
                            base_char + ed.get("end", len(ed["text"])),
                        ),
                        ref_id=generate_entity_id("entity"),
                    )
                )

            return entities

        except Exception as e:
            # Fallback to rule-based extraction
            return self.fallback.extract(text, base_line, base_char)

    def extract_batch(
        self, sentences: list[tuple[str, str, int, int]]
    ) -> dict[str, list[Entity]]:
        """
        Extract entities from multiple sentences in one LLM call.

        Args:
            sentences: List of (node_id, text, base_line, base_char) tuples

        Returns:
            Dict mapping node_id to list of entities
        """
        if self.llm is None or not sentences:
            result = {}
            for node_id, text, base_line, base_char in sentences:
                result[node_id] = self.fallback.extract(text, base_line, base_char)
            return result

        # Build node_id -> (base_line, base_char) mapping
        node_info = {
            node_id: (base_line, base_char)
            for node_id, _, base_line, base_char in sentences
        }

        try:
            # Build sentences text with node IDs directly
            sentences_text = "\n".join(
                f"[{node_id}]: {text}" for node_id, text, _, _ in sentences
            )

            prompt = self.BATCH_EXTRACTION_PROMPT.format(sentences=sentences_text)
            response = self.llm.invoke(prompt)

            content = (
                response.content if hasattr(response, "content") else str(response)
            )

            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if not json_match:
                result = {}
                for node_id, text, base_line, base_char in sentences:
                    result[node_id] = self.fallback.extract(text, base_line, base_char)
                return result

            batch_result = json.loads(json_match.group(0))

            # Map results using node IDs directly
            result = {}
            for node_id, text, base_line, base_char in sentences:
                entity_dicts = batch_result.get(node_id, [])

                entities = []
                for ed in entity_dicts:
                    try:
                        label = Label[ed["label"].upper()]
                    except (KeyError, ValueError):
                        label = Label.OTHER

                    # Simplified: just use text position, no need for precise range
                    entities.append(
                        Entity(
                            text=ed["text"],
                            label=label,
                            range=create_range(
                                base_line,
                                base_char,
                                base_line,
                                base_char + len(ed["text"]),
                            ),
                            ref_id=generate_entity_id("entity"),
                        )
                    )
                result[node_id] = entities

            return result

        except Exception as e:
            result = {}
            for node_id, text, base_line, base_char in sentences:
                result[node_id] = self.fallback.extract(text, base_line, base_char)
            return result


def extract_entities(state: PSGPState) -> PSGPState:
    """
    LangGraph node: Extract entities from sentence nodes.

    Updates SENTENCE nodes with extracted entities.
    Uses LLM if available in state, otherwise falls back to rules.
    Supports batch processing for efficiency.
    """
    nodes = state["nodes"]
    llm = state.get("llm")
    use_llm = state.get("use_llm_for_entities", True)
    batch_size = state.get("entity_batch_size", 10)  # Configurable batch size

    # Choose extractor based on LLM availability
    if llm is not None and use_llm:
        extractor = LLMEntityExtractor(llm=llm, batch_size=batch_size)
        print("  [extract_entities] Using LLM extractor (batch mode)")
    else:
        extractor = RuleBasedEntityExtractor()
        print("  [extract_entities] Using rule-based extractor")

    # Collect sentence nodes for batch processing
    sentence_nodes = [
        (i, node) for i, node in enumerate(nodes) if node.kind == NodeKind.SENTENCE
    ]
    sentence_count = len(sentence_nodes)

    if llm is not None and use_llm and sentence_count > 0:
        # Batch processing with LLM
        print(
            f"  [extract_entities] Processing {sentence_count} sentences in batches of {batch_size}..."
        )

        # Map node_id -> entities
        all_entities: dict[str, list[Entity]] = {}

        # Process in batches
        for batch_start in range(0, sentence_count, batch_size):
            batch_end = min(batch_start + batch_size, sentence_count)
            batch = sentence_nodes[batch_start:batch_end]

            print(
                f"  [extract_entities] Batch {batch_start // batch_size + 1}: sentences {batch_start + 1}-{batch_end}...",
                end="",
                flush=True,
            )

            # Prepare batch data: (node_id, text, base_line, base_char)
            batch_data = [
                (
                    node.id,
                    node.content,
                    int(node.location.start.line),
                    int(node.location.start.character),
                )
                for _, node in batch
            ]

            # Extract entities for batch
            batch_entities = extractor.extract_batch(batch_data)
            all_entities.update(batch_entities)

            total_found = sum(len(entities) for entities in batch_entities.values())
            print(f" found {total_found} entities")

        # Update nodes with extracted entities
        updated_nodes: list[SemanticNode] = []
        for node in nodes:
            if node.kind == NodeKind.SENTENCE and node.id in all_entities:
                updated_node = SemanticNode(
                    id=node.id,
                    kind=node.kind,
                    content=node.content,
                    entities=all_entities[node.id],
                    index=node.index,
                    location=node.location,
                    metadata=node.metadata,
                    parent_id=node.parent_id,
                )
                updated_nodes.append(updated_node)
            else:
                updated_nodes.append(node)
    else:
        # Non-batch processing (rule-based or no sentences)
        updated_nodes: list[SemanticNode] = []
        processed = 0

        for node in nodes:
            if node.kind == NodeKind.SENTENCE:
                processed += 1

                base_line = int(node.location.start.line)
                base_char = int(node.location.start.character)

                entities = extractor.extract(node.content, base_line, base_char)

                updated_node = SemanticNode(
                    id=node.id,
                    kind=node.kind,
                    content=node.content,
                    entities=entities,
                    index=node.index,
                    location=node.location,
                    metadata=node.metadata,
                    parent_id=node.parent_id,
                )
                updated_nodes.append(updated_node)
            else:
                updated_nodes.append(node)

    total_entities = sum(
        len(n.entities)
        for n in updated_nodes
        if n.kind == NodeKind.SENTENCE and n.entities
    )
    print(
        f"  [extract_entities] Done: {sentence_count} sentences, {total_entities} entities total"
    )

    return {
        **state,
        "nodes": updated_nodes,
    }
