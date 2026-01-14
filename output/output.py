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


class Kind(Enum):
    BIB_ENTRY = "BIB_ENTRY"
    FIGURE_IMAGE = "FIGURE_IMAGE"
    SECTION = "SECTION"


class NodeMetadata:
    """Specific metadata types for different node kinds to ensure type safety."""

    authors: Optional[List[str]]
    kind: Optional[Kind]
    title: Optional[str]
    year: Optional[float]
    caption_id: Optional[str]
    url: Optional[str]
    level: Optional[float]

    def __init__(self, authors: Optional[List[str]], kind: Optional[Kind], title: Optional[str], year: Optional[float], caption_id: Optional[str], url: Optional[str], level: Optional[float]) -> None:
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
        kind = from_union([Kind, from_none], obj.get("kind"))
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
            result["kind"] = from_union([lambda x: to_enum(Kind, x), from_none], self.kind)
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


class EdgeCategory(Enum):
    LOGICAL = "LOGICAL"
    REFERENCE = "REFERENCE"
    RHETORICAL = "RHETORICAL"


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
    kind: Optional[Kind]
    title: Optional[str]
    year: Optional[float]
    caption_id: Optional[str]
    url: Optional[str]
    level: Optional[float]

    def __init__(self, authors: Optional[List[str]], kind: Optional[Kind], title: Optional[str], year: Optional[float], caption_id: Optional[str], url: Optional[str], level: Optional[float]) -> None:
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
        kind = from_union([Kind, from_none], obj.get("kind"))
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
            result["kind"] = from_union([lambda x: to_enum(Kind, x), from_none], self.kind)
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
    """The root object exchanged via JSON-RPC."""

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
