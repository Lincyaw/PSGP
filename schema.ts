/**
 * PSGP v1.0 - Paper Semantic Graph Protocol
 * * A protocol for representing the logical and rhetorical structure of scientific papers.
 */

// ==========================================
// 1. Enumerations (Controlled Vocabulary)
// ==========================================

export enum NodeKind {
  // Structure Layer (L0)
  SECTION = "SECTION",
  PARAGRAPH = "PARAGRAPH",
  
  // Atomic Semantic Layer (L1)
  SENTENCE = "SENTENCE",
  MATH_BLOCK = "MATH_BLOCK",
  FIGURE_CAPTION = "FIGURE_CAPTION",
  
  // Asset Layer (L2)
  FIGURE_IMAGE = "FIGURE_IMAGE",
  TABLE_DATA = "TABLE_DATA",
  BIB_ENTRY = "BIB_ENTRY"
}

export enum EdgeCategory {
  RHETORICAL = "RHETORICAL", // Flow: Source -> Previous Context
  LOGICAL = "LOGICAL",       // Argument: Evidence -> Conclusion
  REFERENCE = "REFERENCE"    // Linking: Mention -> Entity
}

export enum EdgeType {
  // --- Category: RHETORICAL ---
  CONTRASTS = "CONTRASTS",       // e.g., "However"
  ELABORATES = "ELABORATES",     // e.g., "Specifically"
  FOLLOWS = "FOLLOWS",           // e.g., "Then"
  SUMMARIZES = "SUMMARIZES",     // e.g., "Therefore" (flow)
  
  // --- Category: LOGICAL ---
  SUPPORTS = "SUPPORTS",         // Evidence -> Claim
  MOTIVATES = "MOTIVATES",       // Problem -> Method
  ADDRESSES = "ADDRESSES",       // Method -> Problem
  ENABLES = "ENABLES",           // Lemma -> Theorem
  VALIDATES = "VALIDATES",       // Data -> Claim
  
  // --- Category: REFERENCE ---
  REFERS_TO = "REFERS_TO",       // Pronoun resolution
  VISUALIZES = "VISUALIZES",     // Figure -> Text
  CITES = "CITES"                // Text -> BibEntry
}

// ==========================================
// 2. Data Types
// ==========================================

export interface Position {
  line: number;
  character: number;
}

export interface Range {
  start: Position;
  end: Position;
}

export interface Entity {
  text: string;
  label: "METHOD" | "METRIC" | "VARIABLE" | "DATASET" | "OTHER";
  range: Range;
}

/**
 * A node in the semantic graph representing a document element.
 */
export interface SemanticNode {
  id: string;
  kind: NodeKind;
  content: string;
  
  /** ID of the parent structure (e.g., Section or Paragraph) */
  parentId?: string;
  
  entities: Entity[];
  location: Range;
  
  /** arbitrary metadata like image URLs, citation IDs, etc. */
  metadata?: { [key: string]: any };
}

/**
 * An edge representing a relationship between two nodes.
 */
export interface SemanticEdge {
  id: string;
  sourceId: string;
  targetId: string;
  
  category: EdgeCategory;
  relationType: EdgeType;
  
  /** The specific word triggering this relation (e.g. "But") */
  connectiveWord?: string;
  
  /** Confidence score of the relationship (0.0 - 1.0) */
  confidence: number;
}

/**
 * The root object exchanged via JSON-RPC.
 */
export interface SemanticGraph {
  docId: string;
  nodes: SemanticNode[];
  edges: SemanticEdge[];
}
