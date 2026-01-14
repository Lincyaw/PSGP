from enum import Enum
from typing import List, Optional, Any, TypeVar, Callable, Type, cast


T = TypeVar("T")
EnumT = TypeVar("EnumT", bound=Enum)


def from_list(f: Callable[[Any], T], x: Any) -> List[T]:
    assert isinstance(x, list)
    return [f(y) for y in x]


def from_str(x: Any) -> str:
    assert isinstance(x, str)
    return x


def from_none(x: Any) -> Any:
    assert x is None
    return x


def from_union(fs, x):
    for f in fs:
        try:
            return f(x)
        except:
            pass
    assert False


def from_float(x: Any) -> float:
    assert isinstance(x, (float, int)) and not isinstance(x, bool)
    return float(x)


def to_enum(c: Type[EnumT], x: Any) -> EnumT:
    assert isinstance(x, c)
    return x.value


def to_float(x: Any) -> float:
    assert isinstance(x, (int, float))
    return x


def to_class(c: Type[T], x: Any) -> dict:
    assert isinstance(x, c)
    return cast(Any, x).to_dict()


def from_bool(x: Any) -> bool:
    assert isinstance(x, bool)
    return x


class NodeMetadataKind(Enum):
    BIB_ENTRY = "BIB_ENTRY"
    FIGURE_IMAGE = "FIGURE_IMAGE"
    SECTION = "SECTION"


class NodeMetadata:
    """Specific metadata types for different node kinds to ensure type safety."""

    authors: Optional[List[str]]
    kind: Optional[NodeMetadataKind]
    title: Optional[str]
    year: Optional[float]
    caption_id: Optional[str]
    url: Optional[str]
    level: Optional[float]

    def __init__(self, authors: Optional[List[str]], kind: Optional[NodeMetadataKind], title: Optional[str], year: Optional[float], caption_id: Optional[str], url: Optional[str], level: Optional[float]) -> None:
        self.authors = authors
        self.kind = kind
        self.title = title
        self.year = year
        self.caption_id = caption_id
        self.url = url
        self.level = level

    @staticmethod
    def from_dict(obj: Any) -> 'NodeMetadata':
        assert isinstance(obj, dict)
        authors = from_union([lambda x: from_list(from_str, x), from_none], obj.get("authors"))
        kind = from_union([NodeMetadataKind, from_none], obj.get("kind"))
        title = from_union([from_str, from_none], obj.get("title"))
        year = from_union([from_float, from_none], obj.get("year"))
        caption_id = from_union([from_str, from_none], obj.get("captionId"))
        url = from_union([from_str, from_none], obj.get("url"))
        level = from_union([from_float, from_none], obj.get("level"))
        return NodeMetadata(authors, kind, title, year, caption_id, url, level)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.authors is not None:
            result["authors"] = from_union([lambda x: from_list(from_str, x), from_none], self.authors)
        if self.kind is not None:
            result["kind"] = from_union([lambda x: to_enum(NodeMetadataKind, x), from_none], self.kind)
        if self.title is not None:
            result["title"] = from_union([from_str, from_none], self.title)
        if self.year is not None:
            result["year"] = from_union([to_float, from_none], self.year)
        if self.caption_id is not None:
            result["captionId"] = from_union([from_str, from_none], self.caption_id)
        if self.url is not None:
            result["url"] = from_union([from_str, from_none], self.url)
        if self.level is not None:
            result["level"] = from_union([to_float, from_none], self.level)
        return result


class Position:
    character: float
    line: float

    def __init__(self, character: float, line: float) -> None:
        self.character = character
        self.line = line

    @staticmethod
    def from_dict(obj: Any) -> 'Position':
        assert isinstance(obj, dict)
        character = from_float(obj.get("character"))
        line = from_float(obj.get("line"))
        return Position(character, line)

    def to_dict(self) -> dict:
        result: dict = {}
        result["character"] = to_float(self.character)
        result["line"] = to_float(self.line)
        return result


class Range:
    """Optional: Specific range within the source node that anchors this edge.
    Useful for linking a specific clause in a paragraph to a figure.
    
    Optional: Specific range within the target node.
    
    Optional: Only parse the specified range.
    If omitted, parse the entire document.
    
    The range at which the diagnostic applies
    """
    end: Position
    start: Position

    def __init__(self, end: Position, start: Position) -> None:
        self.end = end
        self.start = start

    @staticmethod
    def from_dict(obj: Any) -> 'Range':
        assert isinstance(obj, dict)
        end = Position.from_dict(obj.get("end"))
        start = Position.from_dict(obj.get("start"))
        return Range(end, start)

    def to_dict(self) -> dict:
        result: dict = {}
        result["end"] = to_class(Position, self.end)
        result["start"] = to_class(Position, self.start)
        return result


class TextDocumentIdentifier:
    """Text document identifier (follows LSP TextDocumentIdentifier)
    
    The document to parse
    """
    uri: str

    def __init__(self, uri: str) -> None:
        self.uri = uri

    @staticmethod
    def from_dict(obj: Any) -> 'TextDocumentIdentifier':
        assert isinstance(obj, dict)
        uri = from_str(obj.get("uri"))
        return TextDocumentIdentifier(uri)

    def to_dict(self) -> dict:
        result: dict = {}
        result["uri"] = from_str(self.uri)
        return result


class ParseParams:
    """Parameters for psgp/parse request"""

    force: Optional[bool]
    """Whether to force a full re-parse, ignoring cache."""

    range: Optional[Range]
    """Optional: Only parse the specified range.
    If omitted, parse the entire document.
    """
    text_document: TextDocumentIdentifier
    """The document to parse"""

    def __init__(self, force: Optional[bool], range: Optional[Range], text_document: TextDocumentIdentifier) -> None:
        self.force = force
        self.range = range
        self.text_document = text_document

    @staticmethod
    def from_dict(obj: Any) -> 'ParseParams':
        assert isinstance(obj, dict)
        force = from_union([from_bool, from_none], obj.get("force"))
        range = from_union([Range.from_dict, from_none], obj.get("range"))
        text_document = TextDocumentIdentifier.from_dict(obj.get("textDocument"))
        return ParseParams(force, range, text_document)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.force is not None:
            result["force"] = from_union([from_bool, from_none], self.force)
        if self.range is not None:
            result["range"] = from_union([lambda x: to_class(Range, x), from_none], self.range)
        result["textDocument"] = to_class(TextDocumentIdentifier, self.text_document)
        return result


class EdgeCategory(Enum):
    LOGICAL = "LOGICAL"
    REFERENCE = "REFERENCE"
    RHETORICAL = "RHETORICAL"


class GetGraphParams:
    """Parameters for psgp/getGraph request"""

    edge_category_filter: Optional[List[EdgeCategory]]
    """Optional: Filter to return only specific edge categories."""

    min_confidence: Optional[float]
    """Optional: Minimum confidence threshold for edges.
    Edges with confidence below this value will be excluded.
    """
    node_kind_filter: Optional[List[str]]
    """Optional: Filter to return only specific node kinds."""

    text_document: TextDocumentIdentifier

    def __init__(self, edge_category_filter: Optional[List[EdgeCategory]], min_confidence: Optional[float], node_kind_filter: Optional[List[str]], text_document: TextDocumentIdentifier) -> None:
        self.edge_category_filter = edge_category_filter
        self.min_confidence = min_confidence
        self.node_kind_filter = node_kind_filter
        self.text_document = text_document

    @staticmethod
    def from_dict(obj: Any) -> 'GetGraphParams':
        assert isinstance(obj, dict)
        edge_category_filter = from_union([lambda x: from_list(EdgeCategory, x), from_none], obj.get("edgeCategoryFilter"))
        min_confidence = from_union([from_float, from_none], obj.get("minConfidence"))
        node_kind_filter = from_union([lambda x: from_list(from_str, x), from_none], obj.get("nodeKindFilter"))
        text_document = TextDocumentIdentifier.from_dict(obj.get("textDocument"))
        return GetGraphParams(edge_category_filter, min_confidence, node_kind_filter, text_document)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.edge_category_filter is not None:
            result["edgeCategoryFilter"] = from_union([lambda x: from_list(lambda x: to_enum(EdgeCategory, x), x), from_none], self.edge_category_filter)
        if self.min_confidence is not None:
            result["minConfidence"] = from_union([to_float, from_none], self.min_confidence)
        if self.node_kind_filter is not None:
            result["nodeKindFilter"] = from_union([lambda x: from_list(from_str, x), from_none], self.node_kind_filter)
        result["textDocument"] = to_class(TextDocumentIdentifier, self.text_document)
        return result


class ValidateParams:
    """Parameters for psgp/validate request"""

    node_ids: Optional[List[str]]
    """Optional: Only validate the specified node IDs."""

    rule_ids: Optional[List[str]]
    """Optional: Specific validation rules to run.
    If omitted, run all enabled rules.
    """
    text_document: TextDocumentIdentifier

    def __init__(self, node_ids: Optional[List[str]], rule_ids: Optional[List[str]], text_document: TextDocumentIdentifier) -> None:
        self.node_ids = node_ids
        self.rule_ids = rule_ids
        self.text_document = text_document

    @staticmethod
    def from_dict(obj: Any) -> 'ValidateParams':
        assert isinstance(obj, dict)
        node_ids = from_union([lambda x: from_list(from_str, x), from_none], obj.get("nodeIds"))
        rule_ids = from_union([lambda x: from_list(from_str, x), from_none], obj.get("ruleIds"))
        text_document = TextDocumentIdentifier.from_dict(obj.get("textDocument"))
        return ValidateParams(node_ids, rule_ids, text_document)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.node_ids is not None:
            result["nodeIds"] = from_union([lambda x: from_list(from_str, x), from_none], self.node_ids)
        if self.rule_ids is not None:
            result["ruleIds"] = from_union([lambda x: from_list(from_str, x), from_none], self.rule_ids)
        result["textDocument"] = to_class(TextDocumentIdentifier, self.text_document)
        return result


class GetNodeAtParams:
    """Parameters for psgp/getNodeAt request"""

    include_ancestors: Optional[bool]
    """Whether to include ancestor nodes (parent chain)."""

    position: Position
    text_document: TextDocumentIdentifier

    def __init__(self, include_ancestors: Optional[bool], position: Position, text_document: TextDocumentIdentifier) -> None:
        self.include_ancestors = include_ancestors
        self.position = position
        self.text_document = text_document

    @staticmethod
    def from_dict(obj: Any) -> 'GetNodeAtParams':
        assert isinstance(obj, dict)
        include_ancestors = from_union([from_bool, from_none], obj.get("includeAncestors"))
        position = Position.from_dict(obj.get("position"))
        text_document = TextDocumentIdentifier.from_dict(obj.get("textDocument"))
        return GetNodeAtParams(include_ancestors, position, text_document)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.include_ancestors is not None:
            result["includeAncestors"] = from_union([from_bool, from_none], self.include_ancestors)
        result["position"] = to_class(Position, self.position)
        result["textDocument"] = to_class(TextDocumentIdentifier, self.text_document)
        return result


class Direction(Enum):
    """Direction of edges to retrieve.
    - 'incoming': edges where this node is the target
    - 'outgoing': edges where this node is the source
    - 'both': all connected edges
    """
    BOTH = "both"
    INCOMING = "incoming"
    OUTGOING = "outgoing"


class EdgeType(Enum):
    ADDRESSES = "ADDRESSES"
    CAUSES = "CAUSES"
    CITES = "CITES"
    COMPARES_WITH = "COMPARES_WITH"
    CONCESSION = "CONCESSION"
    CONDITIONAL = "CONDITIONAL"
    CONTRADICTS = "CONTRADICTS"
    CONTRASTS = "CONTRASTS"
    DEFINES = "DEFINES"
    ELABORATES = "ELABORATES"
    ENABLES = "ENABLES"
    EXEMPLIFIES = "EXEMPLIFIES"
    FOLLOWS = "FOLLOWS"
    LIMITS = "LIMITS"
    MOTIVATES = "MOTIVATES"
    OUTPERFORMS = "OUTPERFORMS"
    PRECEDES = "PRECEDES"
    REFERS_TO = "REFERS_TO"
    SUMMARIZES = "SUMMARIZES"
    SUPPORTS = "SUPPORTS"
    VALIDATES = "VALIDATES"
    VISUALIZES = "VISUALIZES"


class GetRelatedEdgesParams:
    """Parameters for psgp/getRelatedEdges request"""

    category_filter: Optional[List[EdgeCategory]]
    """Optional: Filter by edge category."""

    direction: Optional[Direction]
    """Direction of edges to retrieve.
    - 'incoming': edges where this node is the target
    - 'outgoing': edges where this node is the source
    - 'both': all connected edges
    """
    node_id: str
    text_document: TextDocumentIdentifier
    type_filter: Optional[List[EdgeType]]
    """Optional: Filter by edge type."""

    def __init__(self, category_filter: Optional[List[EdgeCategory]], direction: Optional[Direction], node_id: str, text_document: TextDocumentIdentifier, type_filter: Optional[List[EdgeType]]) -> None:
        self.category_filter = category_filter
        self.direction = direction
        self.node_id = node_id
        self.text_document = text_document
        self.type_filter = type_filter

    @staticmethod
    def from_dict(obj: Any) -> 'GetRelatedEdgesParams':
        assert isinstance(obj, dict)
        category_filter = from_union([lambda x: from_list(EdgeCategory, x), from_none], obj.get("categoryFilter"))
        direction = from_union([Direction, from_none], obj.get("direction"))
        node_id = from_str(obj.get("nodeId"))
        text_document = TextDocumentIdentifier.from_dict(obj.get("textDocument"))
        type_filter = from_union([lambda x: from_list(EdgeType, x), from_none], obj.get("typeFilter"))
        return GetRelatedEdgesParams(category_filter, direction, node_id, text_document, type_filter)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.category_filter is not None:
            result["categoryFilter"] = from_union([lambda x: from_list(lambda x: to_enum(EdgeCategory, x), x), from_none], self.category_filter)
        if self.direction is not None:
            result["direction"] = from_union([lambda x: to_enum(Direction, x), from_none], self.direction)
        result["nodeId"] = from_str(self.node_id)
        result["textDocument"] = to_class(TextDocumentIdentifier, self.text_document)
        if self.type_filter is not None:
            result["typeFilter"] = from_union([lambda x: from_list(lambda x: to_enum(EdgeType, x), x), from_none], self.type_filter)
        return result


class GetArgumentChainParams:
    """Parameters for psgp/getArgumentChain request"""

    follow_edge_types: Optional[List[EdgeType]]
    """Edge types to follow when building the chain."""

    max_depth: Optional[float]
    """Maximum depth to traverse."""

    node_id: str
    """The target node to trace the argument chain to"""

    text_document: TextDocumentIdentifier

    def __init__(self, follow_edge_types: Optional[List[EdgeType]], max_depth: Optional[float], node_id: str, text_document: TextDocumentIdentifier) -> None:
        self.follow_edge_types = follow_edge_types
        self.max_depth = max_depth
        self.node_id = node_id
        self.text_document = text_document

    @staticmethod
    def from_dict(obj: Any) -> 'GetArgumentChainParams':
        assert isinstance(obj, dict)
        follow_edge_types = from_union([lambda x: from_list(EdgeType, x), from_none], obj.get("followEdgeTypes"))
        max_depth = from_union([from_float, from_none], obj.get("maxDepth"))
        node_id = from_str(obj.get("nodeId"))
        text_document = TextDocumentIdentifier.from_dict(obj.get("textDocument"))
        return GetArgumentChainParams(follow_edge_types, max_depth, node_id, text_document)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.follow_edge_types is not None:
            result["followEdgeTypes"] = from_union([lambda x: from_list(lambda x: to_enum(EdgeType, x), x), from_none], self.follow_edge_types)
        if self.max_depth is not None:
            result["maxDepth"] = from_union([to_float, from_none], self.max_depth)
        result["nodeId"] = from_str(self.node_id)
        result["textDocument"] = to_class(TextDocumentIdentifier, self.text_document)
        return result


class Strength(Enum):
    """Strength of the relationship.
    Useful for distinguishing "suggests" (WEAK) from "proves" (STRONG).
    """
    MODERATE = "MODERATE"
    STRONG = "STRONG"
    WEAK = "WEAK"


class SemanticEdge:
    """An edge representing a relationship between two nodes."""

    category: EdgeCategory
    confidence: float
    """Confidence score of the relationship (0.0 - 1.0)"""

    connective_word: Optional[str]
    """The specific word triggering this relation (e.g. "But")"""

    id: str
    relation_type: EdgeType
    source_id: str
    source_range: Optional[Range]
    """Optional: Specific range within the source node that anchors this edge.
    Useful for linking a specific clause in a paragraph to a figure.
    """
    strength: Optional[Strength]
    """Strength of the relationship.
    Useful for distinguishing "suggests" (WEAK) from "proves" (STRONG).
    """
    target_id: str
    target_range: Optional[Range]
    """Optional: Specific range within the target node."""

    def __init__(self, category: EdgeCategory, confidence: float, connective_word: Optional[str], id: str, relation_type: EdgeType, source_id: str, source_range: Optional[Range], strength: Optional[Strength], target_id: str, target_range: Optional[Range]) -> None:
        self.category = category
        self.confidence = confidence
        self.connective_word = connective_word
        self.id = id
        self.relation_type = relation_type
        self.source_id = source_id
        self.source_range = source_range
        self.strength = strength
        self.target_id = target_id
        self.target_range = target_range

    @staticmethod
    def from_dict(obj: Any) -> 'SemanticEdge':
        assert isinstance(obj, dict)
        category = EdgeCategory(obj.get("category"))
        confidence = from_float(obj.get("confidence"))
        connective_word = from_union([from_str, from_none], obj.get("connectiveWord"))
        id = from_str(obj.get("id"))
        relation_type = EdgeType(obj.get("relationType"))
        source_id = from_str(obj.get("sourceId"))
        source_range = from_union([Range.from_dict, from_none], obj.get("sourceRange"))
        strength = from_union([Strength, from_none], obj.get("strength"))
        target_id = from_str(obj.get("targetId"))
        target_range = from_union([Range.from_dict, from_none], obj.get("targetRange"))
        return SemanticEdge(category, confidence, connective_word, id, relation_type, source_id, source_range, strength, target_id, target_range)

    def to_dict(self) -> dict:
        result: dict = {}
        result["category"] = to_enum(EdgeCategory, self.category)
        result["confidence"] = to_float(self.confidence)
        if self.connective_word is not None:
            result["connectiveWord"] = from_union([from_str, from_none], self.connective_word)
        result["id"] = from_str(self.id)
        result["relationType"] = to_enum(EdgeType, self.relation_type)
        result["sourceId"] = from_str(self.source_id)
        if self.source_range is not None:
            result["sourceRange"] = from_union([lambda x: to_class(Range, x), from_none], self.source_range)
        if self.strength is not None:
            result["strength"] = from_union([lambda x: to_enum(Strength, x), from_none], self.strength)
        result["targetId"] = from_str(self.target_id)
        if self.target_range is not None:
            result["targetRange"] = from_union([lambda x: to_class(Range, x), from_none], self.target_range)
        return result


class Label(Enum):
    BASELINE = "BASELINE"
    DATASET = "DATASET"
    METHOD = "METHOD"
    METRIC = "METRIC"
    OTHER = "OTHER"
    TASK = "TASK"
    VARIABLE = "VARIABLE"


class Entity:
    label: Label
    range: Range
    ref_id: Optional[str]
    """Optional: Canonical ID for coreference resolution.
    e.g. "entity-transformer-model" allows linking "It", "The model", "Transformer" together.
    """
    text: str

    def __init__(self, label: Label, range: Range, ref_id: Optional[str], text: str) -> None:
        self.label = label
        self.range = range
        self.ref_id = ref_id
        self.text = text

    @staticmethod
    def from_dict(obj: Any) -> 'Entity':
        assert isinstance(obj, dict)
        label = Label(obj.get("label"))
        range = Range.from_dict(obj.get("range"))
        ref_id = from_union([from_str, from_none], obj.get("refId"))
        text = from_str(obj.get("text"))
        return Entity(label, range, ref_id, text)

    def to_dict(self) -> dict:
        result: dict = {}
        result["label"] = to_enum(Label, self.label)
        result["range"] = to_class(Range, self.range)
        if self.ref_id is not None:
            result["refId"] = from_union([from_str, from_none], self.ref_id)
        result["text"] = from_str(self.text)
        return result


class NodeKind(Enum):
    """PSGP v1.0 - Paper Semantic Graph Protocol
    * A protocol for representing the logical and rhetorical structure of scientific papers.
    """
    BIB_ENTRY = "BIB_ENTRY"
    CODE_BLOCK = "CODE_BLOCK"
    FIGURE_CAPTION = "FIGURE_CAPTION"
    FIGURE_IMAGE = "FIGURE_IMAGE"
    INLINE_CODE = "INLINE_CODE"
    LIST_ITEM = "LIST_ITEM"
    MATH_BLOCK = "MATH_BLOCK"
    PARAGRAPH = "PARAGRAPH"
    SECTION = "SECTION"
    SENTENCE = "SENTENCE"
    TABLE_DATA = "TABLE_DATA"


class Metadata:
    """arbitrary metadata like image URLs, citation IDs, etc."""

    authors: Optional[List[str]]
    kind: Optional[NodeMetadataKind]
    title: Optional[str]
    year: Optional[float]
    caption_id: Optional[str]
    url: Optional[str]
    level: Optional[float]

    def __init__(self, authors: Optional[List[str]], kind: Optional[NodeMetadataKind], title: Optional[str], year: Optional[float], caption_id: Optional[str], url: Optional[str], level: Optional[float]) -> None:
        self.authors = authors
        self.kind = kind
        self.title = title
        self.year = year
        self.caption_id = caption_id
        self.url = url
        self.level = level

    @staticmethod
    def from_dict(obj: Any) -> 'Metadata':
        assert isinstance(obj, dict)
        authors = from_union([lambda x: from_list(from_str, x), from_none], obj.get("authors"))
        kind = from_union([NodeMetadataKind, from_none], obj.get("kind"))
        title = from_union([from_str, from_none], obj.get("title"))
        year = from_union([from_float, from_none], obj.get("year"))
        caption_id = from_union([from_str, from_none], obj.get("captionId"))
        url = from_union([from_str, from_none], obj.get("url"))
        level = from_union([from_float, from_none], obj.get("level"))
        return Metadata(authors, kind, title, year, caption_id, url, level)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.authors is not None:
            result["authors"] = from_union([lambda x: from_list(from_str, x), from_none], self.authors)
        if self.kind is not None:
            result["kind"] = from_union([lambda x: to_enum(NodeMetadataKind, x), from_none], self.kind)
        if self.title is not None:
            result["title"] = from_union([from_str, from_none], self.title)
        if self.year is not None:
            result["year"] = from_union([to_float, from_none], self.year)
        if self.caption_id is not None:
            result["captionId"] = from_union([from_str, from_none], self.caption_id)
        if self.url is not None:
            result["url"] = from_union([from_str, from_none], self.url)
        if self.level is not None:
            result["level"] = from_union([to_float, from_none], self.level)
        return result


class SemanticNode:
    """A node in the semantic graph representing a document element."""

    content: str
    entities: List[Entity]
    id: str
    index: float
    """The linear index of this node within its parent container.
    Essential for reconstructing the linear document flow (e.g. Paragraph 1, Paragraph 2).
    """
    kind: NodeKind
    location: Range
    metadata: Optional[Metadata]
    """arbitrary metadata like image URLs, citation IDs, etc."""

    parent_id: Optional[str]
    """ID of the parent structure (e.g., Section or Paragraph)"""

    def __init__(self, content: str, entities: List[Entity], id: str, index: float, kind: NodeKind, location: Range, metadata: Optional[Metadata], parent_id: Optional[str]) -> None:
        self.content = content
        self.entities = entities
        self.id = id
        self.index = index
        self.kind = kind
        self.location = location
        self.metadata = metadata
        self.parent_id = parent_id

    @staticmethod
    def from_dict(obj: Any) -> 'SemanticNode':
        assert isinstance(obj, dict)
        content = from_str(obj.get("content"))
        entities = from_list(Entity.from_dict, obj.get("entities"))
        id = from_str(obj.get("id"))
        index = from_float(obj.get("index"))
        kind = NodeKind(obj.get("kind"))
        location = Range.from_dict(obj.get("location"))
        metadata = from_union([Metadata.from_dict, from_none], obj.get("metadata"))
        parent_id = from_union([from_str, from_none], obj.get("parentId"))
        return SemanticNode(content, entities, id, index, kind, location, metadata, parent_id)

    def to_dict(self) -> dict:
        result: dict = {}
        result["content"] = from_str(self.content)
        result["entities"] = from_list(lambda x: to_class(Entity, x), self.entities)
        result["id"] = from_str(self.id)
        result["index"] = to_float(self.index)
        result["kind"] = to_enum(NodeKind, self.kind)
        result["location"] = to_class(Range, self.location)
        if self.metadata is not None:
            result["metadata"] = from_union([lambda x: to_class(Metadata, x), from_none], self.metadata)
        if self.parent_id is not None:
            result["parentId"] = from_union([from_str, from_none], self.parent_id)
        return result


class Severity(Enum):
    ERROR = "ERROR"
    INFO = "INFO"
    WARNING = "WARNING"


class ReviewComment:
    message: str
    node_id: str
    severity: Severity

    def __init__(self, message: str, node_id: str, severity: Severity) -> None:
        self.message = message
        self.node_id = node_id
        self.severity = severity

    @staticmethod
    def from_dict(obj: Any) -> 'ReviewComment':
        assert isinstance(obj, dict)
        message = from_str(obj.get("message"))
        node_id = from_str(obj.get("nodeId"))
        severity = Severity(obj.get("severity"))
        return ReviewComment(message, node_id, severity)

    def to_dict(self) -> dict:
        result: dict = {}
        result["message"] = from_str(self.message)
        result["nodeId"] = from_str(self.node_id)
        result["severity"] = to_enum(Severity, self.severity)
        return result


class SemanticGraph:
    """The root object exchanged via JSON-RPC.
    
    The generated semantic graph
    """
    doc_id: str
    edges: List[SemanticEdge]
    nodes: List[SemanticNode]
    review_comments: Optional[List[ReviewComment]]
    """Review comments or potential logical flaws.
    Maps to LSP Diagnostics.
    """
    version: float

    def __init__(self, doc_id: str, edges: List[SemanticEdge], nodes: List[SemanticNode], review_comments: Optional[List[ReviewComment]], version: float) -> None:
        self.doc_id = doc_id
        self.edges = edges
        self.nodes = nodes
        self.review_comments = review_comments
        self.version = version

    @staticmethod
    def from_dict(obj: Any) -> 'SemanticGraph':
        assert isinstance(obj, dict)
        doc_id = from_str(obj.get("docId"))
        edges = from_list(SemanticEdge.from_dict, obj.get("edges"))
        nodes = from_list(SemanticNode.from_dict, obj.get("nodes"))
        review_comments = from_union([lambda x: from_list(ReviewComment.from_dict, x), from_none], obj.get("reviewComments"))
        version = from_float(obj.get("version"))
        return SemanticGraph(doc_id, edges, nodes, review_comments, version)

    def to_dict(self) -> dict:
        result: dict = {}
        result["docId"] = from_str(self.doc_id)
        result["edges"] = from_list(lambda x: to_class(SemanticEdge, x), self.edges)
        result["nodes"] = from_list(lambda x: to_class(SemanticNode, x), self.nodes)
        if self.review_comments is not None:
            result["reviewComments"] = from_union([lambda x: from_list(lambda x: to_class(ReviewComment, x), x), from_none], self.review_comments)
        result["version"] = to_float(self.version)
        return result


class Stats:
    """Parsing statistics"""

    edge_count: float
    node_count: float
    parse_time_ms: float

    def __init__(self, edge_count: float, node_count: float, parse_time_ms: float) -> None:
        self.edge_count = edge_count
        self.node_count = node_count
        self.parse_time_ms = parse_time_ms

    @staticmethod
    def from_dict(obj: Any) -> 'Stats':
        assert isinstance(obj, dict)
        edge_count = from_float(obj.get("edgeCount"))
        node_count = from_float(obj.get("nodeCount"))
        parse_time_ms = from_float(obj.get("parseTimeMs"))
        return Stats(edge_count, node_count, parse_time_ms)

    def to_dict(self) -> dict:
        result: dict = {}
        result["edgeCount"] = to_float(self.edge_count)
        result["nodeCount"] = to_float(self.node_count)
        result["parseTimeMs"] = to_float(self.parse_time_ms)
        return result


class ParseResult:
    """Response for psgp/parse request"""

    error: Optional[str]
    """Error message if parsing failed"""

    graph: Optional[SemanticGraph]
    """The generated semantic graph"""

    stats: Optional[Stats]
    """Parsing statistics"""

    success: bool
    """Whether parsing was successful"""

    def __init__(self, error: Optional[str], graph: Optional[SemanticGraph], stats: Optional[Stats], success: bool) -> None:
        self.error = error
        self.graph = graph
        self.stats = stats
        self.success = success

    @staticmethod
    def from_dict(obj: Any) -> 'ParseResult':
        assert isinstance(obj, dict)
        error = from_union([from_str, from_none], obj.get("error"))
        graph = from_union([SemanticGraph.from_dict, from_none], obj.get("graph"))
        stats = from_union([Stats.from_dict, from_none], obj.get("stats"))
        success = from_bool(obj.get("success"))
        return ParseResult(error, graph, stats, success)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.error is not None:
            result["error"] = from_union([from_str, from_none], self.error)
        if self.graph is not None:
            result["graph"] = from_union([lambda x: to_class(SemanticGraph, x), from_none], self.graph)
        if self.stats is not None:
            result["stats"] = from_union([lambda x: to_class(Stats, x), from_none], self.stats)
        result["success"] = from_bool(self.success)
        return result


class GetGraphResult:
    """Response for psgp/getGraph request"""

    graph: SemanticGraph
    is_complete: bool
    """Whether the graph is complete or partial.
    Partial if still parsing or if filters were applied.
    """

    def __init__(self, graph: SemanticGraph, is_complete: bool) -> None:
        self.graph = graph
        self.is_complete = is_complete

    @staticmethod
    def from_dict(obj: Any) -> 'GetGraphResult':
        assert isinstance(obj, dict)
        graph = SemanticGraph.from_dict(obj.get("graph"))
        is_complete = from_bool(obj.get("isComplete"))
        return GetGraphResult(graph, is_complete)

    def to_dict(self) -> dict:
        result: dict = {}
        result["graph"] = to_class(SemanticGraph, self.graph)
        result["isComplete"] = from_bool(self.is_complete)
        return result


class Source(Enum):
    """Source identifier"""

    PSGP = "psgp"


class TextEdit:
    new_text: str
    range: Range

    def __init__(self, new_text: str, range: Range) -> None:
        self.new_text = new_text
        self.range = range

    @staticmethod
    def from_dict(obj: Any) -> 'TextEdit':
        assert isinstance(obj, dict)
        new_text = from_str(obj.get("newText"))
        range = Range.from_dict(obj.get("range"))
        return TextEdit(new_text, range)

    def to_dict(self) -> dict:
        result: dict = {}
        result["newText"] = from_str(self.new_text)
        result["range"] = to_class(Range, self.range)
        return result


class SuggestedFixKind(Enum):
    """The kind of fix.
    'quickfix' for automatic fixes, 'refactor' for structural changes.
    """
    QUICKFIX = "quickfix"
    REFACTOR = "refactor"


class SuggestedFix:
    """A suggested fix for a diagnostic"""

    edits: Optional[List[TextEdit]]
    """Text edits to apply"""

    kind: SuggestedFixKind
    """The kind of fix.
    'quickfix' for automatic fixes, 'refactor' for structural changes.
    """
    requires_user_input: Optional[bool]
    """If true, this fix requires user interaction
    (e.g., adding missing evidence).
    """
    title: str

    def __init__(self, edits: Optional[List[TextEdit]], kind: SuggestedFixKind, requires_user_input: Optional[bool], title: str) -> None:
        self.edits = edits
        self.kind = kind
        self.requires_user_input = requires_user_input
        self.title = title

    @staticmethod
    def from_dict(obj: Any) -> 'SuggestedFix':
        assert isinstance(obj, dict)
        edits = from_union([lambda x: from_list(TextEdit.from_dict, x), from_none], obj.get("edits"))
        kind = SuggestedFixKind(obj.get("kind"))
        requires_user_input = from_union([from_bool, from_none], obj.get("requiresUserInput"))
        title = from_str(obj.get("title"))
        return SuggestedFix(edits, kind, requires_user_input, title)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.edits is not None:
            result["edits"] = from_union([lambda x: from_list(lambda x: to_class(TextEdit, x), x), from_none], self.edits)
        result["kind"] = to_enum(SuggestedFixKind, self.kind)
        if self.requires_user_input is not None:
            result["requiresUserInput"] = from_union([from_bool, from_none], self.requires_user_input)
        result["title"] = from_str(self.title)
        return result


class PSGPDiagnostic:
    """A validation diagnostic (compatible with LSP Diagnostic)"""

    code: str
    """The diagnostic's code (rule ID)"""

    message: str
    """A human-readable message"""

    node_id: Optional[str]
    """Related node ID"""

    range: Range
    """The range at which the diagnostic applies"""

    related_edge_ids: Optional[List[str]]
    """Related edge IDs"""

    severity: float
    """The diagnostic's severity"""

    source: Source
    """Source identifier"""

    suggested_fixes: Optional[List[SuggestedFix]]
    """Suggested fixes, if available.
    Maps to LSP CodeAction.
    """

    def __init__(self, code: str, message: str, node_id: Optional[str], range: Range, related_edge_ids: Optional[List[str]], severity: float, source: Source, suggested_fixes: Optional[List[SuggestedFix]]) -> None:
        self.code = code
        self.message = message
        self.node_id = node_id
        self.range = range
        self.related_edge_ids = related_edge_ids
        self.severity = severity
        self.source = source
        self.suggested_fixes = suggested_fixes

    @staticmethod
    def from_dict(obj: Any) -> 'PSGPDiagnostic':
        assert isinstance(obj, dict)
        code = from_str(obj.get("code"))
        message = from_str(obj.get("message"))
        node_id = from_union([from_str, from_none], obj.get("nodeId"))
        range = Range.from_dict(obj.get("range"))
        related_edge_ids = from_union([lambda x: from_list(from_str, x), from_none], obj.get("relatedEdgeIds"))
        severity = from_float(obj.get("severity"))
        source = Source(obj.get("source"))
        suggested_fixes = from_union([lambda x: from_list(SuggestedFix.from_dict, x), from_none], obj.get("suggestedFixes"))
        return PSGPDiagnostic(code, message, node_id, range, related_edge_ids, severity, source, suggested_fixes)

    def to_dict(self) -> dict:
        result: dict = {}
        result["code"] = from_str(self.code)
        result["message"] = from_str(self.message)
        if self.node_id is not None:
            result["nodeId"] = from_union([from_str, from_none], self.node_id)
        result["range"] = to_class(Range, self.range)
        if self.related_edge_ids is not None:
            result["relatedEdgeIds"] = from_union([lambda x: from_list(from_str, x), from_none], self.related_edge_ids)
        result["severity"] = to_float(self.severity)
        result["source"] = to_enum(Source, self.source)
        if self.suggested_fixes is not None:
            result["suggestedFixes"] = from_union([lambda x: from_list(lambda x: to_class(SuggestedFix, x), x), from_none], self.suggested_fixes)
        return result


class Summary:
    """Summary statistics"""

    error_count: float
    info_count: float
    warning_count: float

    def __init__(self, error_count: float, info_count: float, warning_count: float) -> None:
        self.error_count = error_count
        self.info_count = info_count
        self.warning_count = warning_count

    @staticmethod
    def from_dict(obj: Any) -> 'Summary':
        assert isinstance(obj, dict)
        error_count = from_float(obj.get("errorCount"))
        info_count = from_float(obj.get("infoCount"))
        warning_count = from_float(obj.get("warningCount"))
        return Summary(error_count, info_count, warning_count)

    def to_dict(self) -> dict:
        result: dict = {}
        result["errorCount"] = to_float(self.error_count)
        result["infoCount"] = to_float(self.info_count)
        result["warningCount"] = to_float(self.warning_count)
        return result


class ValidateResult:
    """Response for psgp/validate request"""

    diagnostics: List[PSGPDiagnostic]
    """List of diagnostics found"""

    success: bool
    """Whether validation completed successfully"""

    summary: Summary
    """Summary statistics"""

    def __init__(self, diagnostics: List[PSGPDiagnostic], success: bool, summary: Summary) -> None:
        self.diagnostics = diagnostics
        self.success = success
        self.summary = summary

    @staticmethod
    def from_dict(obj: Any) -> 'ValidateResult':
        assert isinstance(obj, dict)
        diagnostics = from_list(PSGPDiagnostic.from_dict, obj.get("diagnostics"))
        success = from_bool(obj.get("success"))
        summary = Summary.from_dict(obj.get("summary"))
        return ValidateResult(diagnostics, success, summary)

    def to_dict(self) -> dict:
        result: dict = {}
        result["diagnostics"] = from_list(lambda x: to_class(PSGPDiagnostic, x), self.diagnostics)
        result["success"] = from_bool(self.success)
        result["summary"] = to_class(Summary, self.summary)
        return result


class GetNodeAtResult:
    """Response for psgp/getNodeAt request"""

    ancestors: Optional[List[SemanticNode]]
    """Ancestor chain from root to parent, if includeAncestors was true.
    Ordered from root (first) to immediate parent (last).
    """
    node: Optional[SemanticNode]
    """The node at the specified position, or null if none"""

    def __init__(self, ancestors: Optional[List[SemanticNode]], node: Optional[SemanticNode]) -> None:
        self.ancestors = ancestors
        self.node = node

    @staticmethod
    def from_dict(obj: Any) -> 'GetNodeAtResult':
        assert isinstance(obj, dict)
        ancestors = from_union([lambda x: from_list(SemanticNode.from_dict, x), from_none], obj.get("ancestors"))
        node = from_union([SemanticNode.from_dict, from_none], obj.get("node"))
        return GetNodeAtResult(ancestors, node)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.ancestors is not None:
            result["ancestors"] = from_union([lambda x: from_list(lambda x: to_class(SemanticNode, x), x), from_none], self.ancestors)
        result["node"] = from_union([lambda x: to_class(SemanticNode, x), from_none], self.node)
        return result


class RecordStringSemanticNode:
    """Related nodes referenced by the edges.
    Map from node ID to node.
    """
    pass

    def __init__(self, ) -> None:
        pass

    @staticmethod
    def from_dict(obj: Any) -> 'RecordStringSemanticNode':
        assert isinstance(obj, dict)
        return RecordStringSemanticNode()

    def to_dict(self) -> dict:
        result: dict = {}
        return result


class GetRelatedEdgesResult:
    """Response for psgp/getRelatedEdges request"""

    incoming: List[SemanticEdge]
    """Edges where this node is the target"""

    outgoing: List[SemanticEdge]
    """Edges where this node is the source"""

    related_nodes: RecordStringSemanticNode
    """Related nodes referenced by the edges.
    Map from node ID to node.
    """

    def __init__(self, incoming: List[SemanticEdge], outgoing: List[SemanticEdge], related_nodes: RecordStringSemanticNode) -> None:
        self.incoming = incoming
        self.outgoing = outgoing
        self.related_nodes = related_nodes

    @staticmethod
    def from_dict(obj: Any) -> 'GetRelatedEdgesResult':
        assert isinstance(obj, dict)
        incoming = from_list(SemanticEdge.from_dict, obj.get("incoming"))
        outgoing = from_list(SemanticEdge.from_dict, obj.get("outgoing"))
        related_nodes = RecordStringSemanticNode.from_dict(obj.get("relatedNodes"))
        return GetRelatedEdgesResult(incoming, outgoing, related_nodes)

    def to_dict(self) -> dict:
        result: dict = {}
        result["incoming"] = from_list(lambda x: to_class(SemanticEdge, x), self.incoming)
        result["outgoing"] = from_list(lambda x: to_class(SemanticEdge, x), self.outgoing)
        result["relatedNodes"] = to_class(RecordStringSemanticNode, self.related_nodes)
        return result


class ArgumentChainStep:
    """A step in the argument chain"""

    depth: float
    edge: Optional[SemanticEdge]
    """An edge representing a relationship between two nodes."""

    node: SemanticNode

    def __init__(self, depth: float, edge: Optional[SemanticEdge], node: SemanticNode) -> None:
        self.depth = depth
        self.edge = edge
        self.node = node

    @staticmethod
    def from_dict(obj: Any) -> 'ArgumentChainStep':
        assert isinstance(obj, dict)
        depth = from_float(obj.get("depth"))
        edge = from_union([SemanticEdge.from_dict, from_none], obj.get("edge"))
        node = SemanticNode.from_dict(obj.get("node"))
        return ArgumentChainStep(depth, edge, node)

    def to_dict(self) -> dict:
        result: dict = {}
        result["depth"] = to_float(self.depth)
        if self.edge is not None:
            result["edge"] = from_union([lambda x: to_class(SemanticEdge, x), from_none], self.edge)
        result["node"] = to_class(SemanticNode, self.node)
        return result


class WeakestLink:
    """Weakest link in the chain (lowest confidence edge)."""

    confidence: float
    edge: SemanticEdge

    def __init__(self, confidence: float, edge: SemanticEdge) -> None:
        self.confidence = confidence
        self.edge = edge

    @staticmethod
    def from_dict(obj: Any) -> 'WeakestLink':
        assert isinstance(obj, dict)
        confidence = from_float(obj.get("confidence"))
        edge = SemanticEdge.from_dict(obj.get("edge"))
        return WeakestLink(confidence, edge)

    def to_dict(self) -> dict:
        result: dict = {}
        result["confidence"] = to_float(self.confidence)
        result["edge"] = to_class(SemanticEdge, self.edge)
        return result


class GetArgumentChainResult:
    """Response for psgp/getArgumentChain request"""

    branches: Optional[List[List[ArgumentChainStep]]]
    """Alternative branches in the argument.
    Useful when multiple evidence sources support the same claim.
    """
    chain: List[ArgumentChainStep]
    """The argument chain as a list of steps.
    First element is the root/premise, last is the target node.
    """
    weakest_link: Optional[WeakestLink]
    """Weakest link in the chain (lowest confidence edge)."""

    def __init__(self, branches: Optional[List[List[ArgumentChainStep]]], chain: List[ArgumentChainStep], weakest_link: Optional[WeakestLink]) -> None:
        self.branches = branches
        self.chain = chain
        self.weakest_link = weakest_link

    @staticmethod
    def from_dict(obj: Any) -> 'GetArgumentChainResult':
        assert isinstance(obj, dict)
        branches = from_union([lambda x: from_list(lambda x: from_list(ArgumentChainStep.from_dict, x), x), from_none], obj.get("branches"))
        chain = from_list(ArgumentChainStep.from_dict, obj.get("chain"))
        weakest_link = from_union([WeakestLink.from_dict, from_none], obj.get("weakestLink"))
        return GetArgumentChainResult(branches, chain, weakest_link)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.branches is not None:
            result["branches"] = from_union([lambda x: from_list(lambda x: from_list(lambda x: to_class(ArgumentChainStep, x), x), x), from_none], self.branches)
        result["chain"] = from_list(lambda x: to_class(ArgumentChainStep, x), self.chain)
        if self.weakest_link is not None:
            result["weakestLink"] = from_union([lambda x: to_class(WeakestLink, x), from_none], self.weakest_link)
        return result


class Changes:
    """For incremental updates, the IDs of added/modified/removed nodes."""

    added_edge_ids: List[str]
    added_node_ids: List[str]
    modified_edge_ids: List[str]
    modified_node_ids: List[str]
    removed_edge_ids: List[str]
    removed_node_ids: List[str]

    def __init__(self, added_edge_ids: List[str], added_node_ids: List[str], modified_edge_ids: List[str], modified_node_ids: List[str], removed_edge_ids: List[str], removed_node_ids: List[str]) -> None:
        self.added_edge_ids = added_edge_ids
        self.added_node_ids = added_node_ids
        self.modified_edge_ids = modified_edge_ids
        self.modified_node_ids = modified_node_ids
        self.removed_edge_ids = removed_edge_ids
        self.removed_node_ids = removed_node_ids

    @staticmethod
    def from_dict(obj: Any) -> 'Changes':
        assert isinstance(obj, dict)
        added_edge_ids = from_list(from_str, obj.get("addedEdgeIds"))
        added_node_ids = from_list(from_str, obj.get("addedNodeIds"))
        modified_edge_ids = from_list(from_str, obj.get("modifiedEdgeIds"))
        modified_node_ids = from_list(from_str, obj.get("modifiedNodeIds"))
        removed_edge_ids = from_list(from_str, obj.get("removedEdgeIds"))
        removed_node_ids = from_list(from_str, obj.get("removedNodeIds"))
        return Changes(added_edge_ids, added_node_ids, modified_edge_ids, modified_node_ids, removed_edge_ids, removed_node_ids)

    def to_dict(self) -> dict:
        result: dict = {}
        result["addedEdgeIds"] = from_list(from_str, self.added_edge_ids)
        result["addedNodeIds"] = from_list(from_str, self.added_node_ids)
        result["modifiedEdgeIds"] = from_list(from_str, self.modified_edge_ids)
        result["modifiedNodeIds"] = from_list(from_str, self.modified_node_ids)
        result["removedEdgeIds"] = from_list(from_str, self.removed_edge_ids)
        result["removedNodeIds"] = from_list(from_str, self.removed_node_ids)
        return result


class UpdateType(Enum):
    """Type of update.
    - 'full': Complete graph replacement
    - 'incremental': Partial update
    """
    FULL = "full"
    INCREMENTAL = "incremental"


class GraphUpdatedParams:
    """Notification: psgp/graphUpdated
    Sent when the semantic graph for a document has been updated.
    """
    changes: Optional[Changes]
    """For incremental updates, the IDs of added/modified/removed nodes."""

    text_document: TextDocumentIdentifier
    update_type: UpdateType
    """Type of update.
    - 'full': Complete graph replacement
    - 'incremental': Partial update
    """
    version: float
    """The new version number of the graph"""

    def __init__(self, changes: Optional[Changes], text_document: TextDocumentIdentifier, update_type: UpdateType, version: float) -> None:
        self.changes = changes
        self.text_document = text_document
        self.update_type = update_type
        self.version = version

    @staticmethod
    def from_dict(obj: Any) -> 'GraphUpdatedParams':
        assert isinstance(obj, dict)
        changes = from_union([Changes.from_dict, from_none], obj.get("changes"))
        text_document = TextDocumentIdentifier.from_dict(obj.get("textDocument"))
        update_type = UpdateType(obj.get("updateType"))
        version = from_float(obj.get("version"))
        return GraphUpdatedParams(changes, text_document, update_type, version)

    def to_dict(self) -> dict:
        result: dict = {}
        if self.changes is not None:
            result["changes"] = from_union([lambda x: to_class(Changes, x), from_none], self.changes)
        result["textDocument"] = to_class(TextDocumentIdentifier, self.text_document)
        result["updateType"] = to_enum(UpdateType, self.update_type)
        result["version"] = to_float(self.version)
        return result


class ParseProgressKind(Enum):
    """Parse progress state
    
    Current progress state
    """
    BUILDING_EDGES = "buildingEdges"
    BUILDING_NODES = "buildingNodes"
    COMPLETED = "completed"
    FAILED = "failed"
    PARSING = "parsing"
    STARTED = "started"
    VALIDATING = "validating"


class PartialResult:
    """Partial results available so far.
    Useful for streaming UI updates.
    """
    edge_count: float
    node_count: float

    def __init__(self, edge_count: float, node_count: float) -> None:
        self.edge_count = edge_count
        self.node_count = node_count

    @staticmethod
    def from_dict(obj: Any) -> 'PartialResult':
        assert isinstance(obj, dict)
        edge_count = from_float(obj.get("edgeCount"))
        node_count = from_float(obj.get("nodeCount"))
        return PartialResult(edge_count, node_count)

    def to_dict(self) -> dict:
        result: dict = {}
        result["edgeCount"] = to_float(self.edge_count)
        result["nodeCount"] = to_float(self.node_count)
        return result


class ParseProgressParams:
    """Notification: psgp/parseProgress
    Sent to report progress during document parsing.
    """
    kind: ParseProgressKind
    """Current progress state"""

    message: Optional[str]
    """Human-readable message"""

    partial_result: Optional[PartialResult]
    """Partial results available so far.
    Useful for streaming UI updates.
    """
    percentage: Optional[float]
    """Progress percentage (0-100).
    May be undefined if progress is indeterminate.
    """
    text_document: TextDocumentIdentifier

    def __init__(self, kind: ParseProgressKind, message: Optional[str], partial_result: Optional[PartialResult], percentage: Optional[float], text_document: TextDocumentIdentifier) -> None:
        self.kind = kind
        self.message = message
        self.partial_result = partial_result
        self.percentage = percentage
        self.text_document = text_document

    @staticmethod
    def from_dict(obj: Any) -> 'ParseProgressParams':
        assert isinstance(obj, dict)
        kind = ParseProgressKind(obj.get("kind"))
        message = from_union([from_str, from_none], obj.get("message"))
        partial_result = from_union([PartialResult.from_dict, from_none], obj.get("partialResult"))
        percentage = from_union([from_float, from_none], obj.get("percentage"))
        text_document = TextDocumentIdentifier.from_dict(obj.get("textDocument"))
        return ParseProgressParams(kind, message, partial_result, percentage, text_document)

    def to_dict(self) -> dict:
        result: dict = {}
        result["kind"] = to_enum(ParseProgressKind, self.kind)
        if self.message is not None:
            result["message"] = from_union([from_str, from_none], self.message)
        if self.partial_result is not None:
            result["partialResult"] = from_union([lambda x: to_class(PartialResult, x), from_none], self.partial_result)
        if self.percentage is not None:
            result["percentage"] = from_union([to_float, from_none], self.percentage)
        result["textDocument"] = to_class(TextDocumentIdentifier, self.text_document)
        return result


class SupportedFormat(Enum):
    LATEX = "latex"
    MARKDOWN = "markdown"
    PLAINTEXT = "plaintext"


class PSGPServerCapabilities:
    """PSGP-specific server capabilities.
    Advertised in InitializeResult.capabilities.experimental.psgp
    """
    argument_chain_provider: bool
    """Supports psgp/getArgumentChain"""

    graph_provider: bool
    """Supports psgp/getGraph"""

    incremental_updates: bool
    """Supports incremental graph updates"""

    node_at_provider: bool
    """Supports psgp/getNodeAt"""

    parse_provider: bool
    """Supports psgp/parse"""

    progress_notifications: bool
    """Supports progress notifications"""

    related_edges_provider: bool
    """Supports psgp/getRelatedEdges"""

    supported_formats: List[SupportedFormat]
    """Supported document formats"""

    supported_validation_rules: List[str]
    """List of supported validation rule IDs"""

    validate_provider: bool
    """Supports psgp/validate"""

    def __init__(self, argument_chain_provider: bool, graph_provider: bool, incremental_updates: bool, node_at_provider: bool, parse_provider: bool, progress_notifications: bool, related_edges_provider: bool, supported_formats: List[SupportedFormat], supported_validation_rules: List[str], validate_provider: bool) -> None:
        self.argument_chain_provider = argument_chain_provider
        self.graph_provider = graph_provider
        self.incremental_updates = incremental_updates
        self.node_at_provider = node_at_provider
        self.parse_provider = parse_provider
        self.progress_notifications = progress_notifications
        self.related_edges_provider = related_edges_provider
        self.supported_formats = supported_formats
        self.supported_validation_rules = supported_validation_rules
        self.validate_provider = validate_provider

    @staticmethod
    def from_dict(obj: Any) -> 'PSGPServerCapabilities':
        assert isinstance(obj, dict)
        argument_chain_provider = from_bool(obj.get("argumentChainProvider"))
        graph_provider = from_bool(obj.get("graphProvider"))
        incremental_updates = from_bool(obj.get("incrementalUpdates"))
        node_at_provider = from_bool(obj.get("nodeAtProvider"))
        parse_provider = from_bool(obj.get("parseProvider"))
        progress_notifications = from_bool(obj.get("progressNotifications"))
        related_edges_provider = from_bool(obj.get("relatedEdgesProvider"))
        supported_formats = from_list(SupportedFormat, obj.get("supportedFormats"))
        supported_validation_rules = from_list(from_str, obj.get("supportedValidationRules"))
        validate_provider = from_bool(obj.get("validateProvider"))
        return PSGPServerCapabilities(argument_chain_provider, graph_provider, incremental_updates, node_at_provider, parse_provider, progress_notifications, related_edges_provider, supported_formats, supported_validation_rules, validate_provider)

    def to_dict(self) -> dict:
        result: dict = {}
        result["argumentChainProvider"] = from_bool(self.argument_chain_provider)
        result["graphProvider"] = from_bool(self.graph_provider)
        result["incrementalUpdates"] = from_bool(self.incremental_updates)
        result["nodeAtProvider"] = from_bool(self.node_at_provider)
        result["parseProvider"] = from_bool(self.parse_provider)
        result["progressNotifications"] = from_bool(self.progress_notifications)
        result["relatedEdgesProvider"] = from_bool(self.related_edges_provider)
        result["supportedFormats"] = from_list(lambda x: to_enum(SupportedFormat, x), self.supported_formats)
        result["supportedValidationRules"] = from_list(from_str, self.supported_validation_rules)
        result["validateProvider"] = from_bool(self.validate_provider)
        return result


class PSGPClientCapabilities:
    """Client capabilities for PSGP.
    Sent in InitializeParams.capabilities.experimental.psgp
    """
    graph_updated_notification: bool
    """Client supports graphUpdated notifications"""

    parse_progress_notification: bool
    """Client supports parseProgress notifications"""

    streaming_support: bool
    """Client supports streaming partial results"""

    def __init__(self, graph_updated_notification: bool, parse_progress_notification: bool, streaming_support: bool) -> None:
        self.graph_updated_notification = graph_updated_notification
        self.parse_progress_notification = parse_progress_notification
        self.streaming_support = streaming_support

    @staticmethod
    def from_dict(obj: Any) -> 'PSGPClientCapabilities':
        assert isinstance(obj, dict)
        graph_updated_notification = from_bool(obj.get("graphUpdatedNotification"))
        parse_progress_notification = from_bool(obj.get("parseProgressNotification"))
        streaming_support = from_bool(obj.get("streamingSupport"))
        return PSGPClientCapabilities(graph_updated_notification, parse_progress_notification, streaming_support)

    def to_dict(self) -> dict:
        result: dict = {}
        result["graphUpdatedNotification"] = from_bool(self.graph_updated_notification)
        result["parseProgressNotification"] = from_bool(self.parse_progress_notification)
        result["streamingSupport"] = from_bool(self.streaming_support)
        return result


def node_kind_from_dict(s: Any) -> NodeKind:
    return NodeKind(s)


def node_kind_to_dict(x: NodeKind) -> Any:
    return to_enum(NodeKind, x)


def edge_category_from_dict(s: Any) -> EdgeCategory:
    return EdgeCategory(s)


def edge_category_to_dict(x: EdgeCategory) -> Any:
    return to_enum(EdgeCategory, x)


def edge_type_from_dict(s: Any) -> EdgeType:
    return EdgeType(s)


def edge_type_to_dict(x: EdgeType) -> Any:
    return to_enum(EdgeType, x)


def position_from_dict(s: Any) -> Position:
    return Position.from_dict(s)


def position_to_dict(x: Position) -> Any:
    return to_class(Position, x)


def range_from_dict(s: Any) -> Range:
    return Range.from_dict(s)


def range_to_dict(x: Range) -> Any:
    return to_class(Range, x)


def entity_from_dict(s: Any) -> Entity:
    return Entity.from_dict(s)


def entity_to_dict(x: Entity) -> Any:
    return to_class(Entity, x)


def node_metadata_from_dict(s: Any) -> NodeMetadata:
    return NodeMetadata.from_dict(s)


def node_metadata_to_dict(x: NodeMetadata) -> Any:
    return to_class(NodeMetadata, x)


def semantic_node_from_dict(s: Any) -> SemanticNode:
    return SemanticNode.from_dict(s)


def semantic_node_to_dict(x: SemanticNode) -> Any:
    return to_class(SemanticNode, x)


def semantic_edge_from_dict(s: Any) -> SemanticEdge:
    return SemanticEdge.from_dict(s)


def semantic_edge_to_dict(x: SemanticEdge) -> Any:
    return to_class(SemanticEdge, x)


def semantic_graph_from_dict(s: Any) -> SemanticGraph:
    return SemanticGraph.from_dict(s)


def semantic_graph_to_dict(x: SemanticGraph) -> Any:
    return to_class(SemanticGraph, x)


def text_document_identifier_from_dict(s: Any) -> TextDocumentIdentifier:
    return TextDocumentIdentifier.from_dict(s)


def text_document_identifier_to_dict(x: TextDocumentIdentifier) -> Any:
    return to_class(TextDocumentIdentifier, x)


def parse_params_from_dict(s: Any) -> ParseParams:
    return ParseParams.from_dict(s)


def parse_params_to_dict(x: ParseParams) -> Any:
    return to_class(ParseParams, x)


def get_graph_params_from_dict(s: Any) -> GetGraphParams:
    return GetGraphParams.from_dict(s)


def get_graph_params_to_dict(x: GetGraphParams) -> Any:
    return to_class(GetGraphParams, x)


def validate_params_from_dict(s: Any) -> ValidateParams:
    return ValidateParams.from_dict(s)


def validate_params_to_dict(x: ValidateParams) -> Any:
    return to_class(ValidateParams, x)


def get_node_at_params_from_dict(s: Any) -> GetNodeAtParams:
    return GetNodeAtParams.from_dict(s)


def get_node_at_params_to_dict(x: GetNodeAtParams) -> Any:
    return to_class(GetNodeAtParams, x)


def get_related_edges_params_from_dict(s: Any) -> GetRelatedEdgesParams:
    return GetRelatedEdgesParams.from_dict(s)


def get_related_edges_params_to_dict(x: GetRelatedEdgesParams) -> Any:
    return to_class(GetRelatedEdgesParams, x)


def get_argument_chain_params_from_dict(s: Any) -> GetArgumentChainParams:
    return GetArgumentChainParams.from_dict(s)


def get_argument_chain_params_to_dict(x: GetArgumentChainParams) -> Any:
    return to_class(GetArgumentChainParams, x)


def parse_result_from_dict(s: Any) -> ParseResult:
    return ParseResult.from_dict(s)


def parse_result_to_dict(x: ParseResult) -> Any:
    return to_class(ParseResult, x)


def get_graph_result_from_dict(s: Any) -> GetGraphResult:
    return GetGraphResult.from_dict(s)


def get_graph_result_to_dict(x: GetGraphResult) -> Any:
    return to_class(GetGraphResult, x)


def diagnostic_severity_from_dict(s: Any) -> float:
    return from_float(s)


def diagnostic_severity_to_dict(x: float) -> Any:
    return to_float(x)


def psgp_diagnostic_from_dict(s: Any) -> PSGPDiagnostic:
    return PSGPDiagnostic.from_dict(s)


def psgp_diagnostic_to_dict(x: PSGPDiagnostic) -> Any:
    return to_class(PSGPDiagnostic, x)


def suggested_fix_from_dict(s: Any) -> SuggestedFix:
    return SuggestedFix.from_dict(s)


def suggested_fix_to_dict(x: SuggestedFix) -> Any:
    return to_class(SuggestedFix, x)


def text_edit_from_dict(s: Any) -> TextEdit:
    return TextEdit.from_dict(s)


def text_edit_to_dict(x: TextEdit) -> Any:
    return to_class(TextEdit, x)


def validate_result_from_dict(s: Any) -> ValidateResult:
    return ValidateResult.from_dict(s)


def validate_result_to_dict(x: ValidateResult) -> Any:
    return to_class(ValidateResult, x)


def get_node_at_result_from_dict(s: Any) -> GetNodeAtResult:
    return GetNodeAtResult.from_dict(s)


def get_node_at_result_to_dict(x: GetNodeAtResult) -> Any:
    return to_class(GetNodeAtResult, x)


def get_related_edges_result_from_dict(s: Any) -> GetRelatedEdgesResult:
    return GetRelatedEdgesResult.from_dict(s)


def get_related_edges_result_to_dict(x: GetRelatedEdgesResult) -> Any:
    return to_class(GetRelatedEdgesResult, x)


def argument_chain_step_from_dict(s: Any) -> ArgumentChainStep:
    return ArgumentChainStep.from_dict(s)


def argument_chain_step_to_dict(x: ArgumentChainStep) -> Any:
    return to_class(ArgumentChainStep, x)


def get_argument_chain_result_from_dict(s: Any) -> GetArgumentChainResult:
    return GetArgumentChainResult.from_dict(s)


def get_argument_chain_result_to_dict(x: GetArgumentChainResult) -> Any:
    return to_class(GetArgumentChainResult, x)


def graph_updated_params_from_dict(s: Any) -> GraphUpdatedParams:
    return GraphUpdatedParams.from_dict(s)


def graph_updated_params_to_dict(x: GraphUpdatedParams) -> Any:
    return to_class(GraphUpdatedParams, x)


def parse_progress_kind_from_dict(s: Any) -> ParseProgressKind:
    return ParseProgressKind(s)


def parse_progress_kind_to_dict(x: ParseProgressKind) -> Any:
    return to_enum(ParseProgressKind, x)


def parse_progress_params_from_dict(s: Any) -> ParseProgressParams:
    return ParseProgressParams.from_dict(s)


def parse_progress_params_to_dict(x: ParseProgressParams) -> Any:
    return to_class(ParseProgressParams, x)


def psgp_server_capabilities_from_dict(s: Any) -> PSGPServerCapabilities:
    return PSGPServerCapabilities.from_dict(s)


def psgp_server_capabilities_to_dict(x: PSGPServerCapabilities) -> Any:
    return to_class(PSGPServerCapabilities, x)


def psgp_client_capabilities_from_dict(s: Any) -> PSGPClientCapabilities:
    return PSGPClientCapabilities.from_dict(s)


def psgp_client_capabilities_to_dict(x: PSGPClientCapabilities) -> Any:
    return to_class(PSGPClientCapabilities, x)


def record_string_semantic_node_from_dict(s: Any) -> RecordStringSemanticNode:
    return RecordStringSemanticNode.from_dict(s)


def record_string_semantic_node_to_dict(x: RecordStringSemanticNode) -> Any:
    return to_class(RecordStringSemanticNode, x)
