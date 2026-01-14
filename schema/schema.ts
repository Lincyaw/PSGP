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
  LIST_ITEM = "LIST_ITEM",
  
  // Atomic Semantic Layer (L1)
  SENTENCE = "SENTENCE",
  MATH_BLOCK = "MATH_BLOCK",
  FIGURE_CAPTION = "FIGURE_CAPTION",
  CODE_BLOCK = "CODE_BLOCK",
  INLINE_CODE = "INLINE_CODE",
  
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
  CONCESSION = "CONCESSION",     // e.g., "Although" (Acknowledging a point)
  ELABORATES = "ELABORATES",     // e.g., "Specifically"
  FOLLOWS = "FOLLOWS",           // e.g., "Then"
  SUMMARIZES = "SUMMARIZES",     // e.g., "Therefore" (flow) or Paragraph -> Section
  
  // --- Category: LOGICAL ---
  SUPPORTS = "SUPPORTS",         // Evidence -> Claim
  EXEMPLIFIES = "EXEMPLIFIES",   // Example -> General Statement
  MOTIVATES = "MOTIVATES",       // Problem -> Method
  ADDRESSES = "ADDRESSES",       // Method -> Problem
  ENABLES = "ENABLES",           // Lemma -> Theorem
  CAUSES = "CAUSES",             // Direct causation
  VALIDATES = "VALIDATES",       // Data -> Claim
  CONTRADICTS = "CONTRADICTS",   // Evidence -> Claim (Negative)
  LIMITS = "LIMITS",             // Constraint -> Method
  CONDITIONAL = "CONDITIONAL",   // e.g., "If... then..." (Logical condition)
  COMPARES_WITH = "COMPARES_WITH", // Method A <-> Method B
  OUTPERFORMS = "OUTPERFORMS",   // Method A -> Method B (Result)
  PRECEDES = "PRECEDES",         // Step A -> Step B (Logical/Temporal order)
  
  // --- Category: REFERENCE ---
  REFERS_TO = "REFERS_TO",       // Pronoun resolution
  VISUALIZES = "VISUALIZES",     // Figure -> Text
  CITES = "CITES",               // Text -> BibEntry
  DEFINES = "DEFINES"            // Text -> Variable/Term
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
  label: "METHOD" | "METRIC" | "VARIABLE" | "DATASET" | "TASK" | "BASELINE" | "OTHER";
  range: Range;
  /** 
   * Optional: Canonical ID for coreference resolution.
   * e.g. "entity-transformer-model" allows linking "It", "The model", "Transformer" together.
   */
  refId?: string;
}

/**
 * Specific metadata types for different node kinds to ensure type safety.
 */
export type NodeMetadata = 
  | { kind: 'BIB_ENTRY'; authors: string[]; year: number; title: string }
  | { kind: 'FIGURE_IMAGE'; url: string; captionId?: string }
  | { kind: 'SECTION'; level: number; title: string } // e.g. level 1 for H1, 2 for H2
  | { [key: string]: any };

/**
 * A node in the semantic graph representing a document element.
 */
export interface SemanticNode {
  id: string;
  kind: NodeKind;
  content: string;
  
  /** ID of the parent structure (e.g., Section or Paragraph) */
  parentId?: string;

  /** 
   * The linear index of this node within its parent container. 
   * Essential for reconstructing the linear document flow (e.g. Paragraph 1, Paragraph 2).
   */
  index: number;
  
  entities: Entity[];
  location: Range;
  
  /** arbitrary metadata like image URLs, citation IDs, etc. */
  metadata?: NodeMetadata;
}

/**
 * An edge representing a relationship between two nodes.
 */
export interface SemanticEdge {
  id: string;
  sourceId: string;
  targetId: string;
  
  /** 
   * Optional: Specific range within the source node that anchors this edge.
   * Useful for linking a specific clause in a paragraph to a figure.
   */
  sourceRange?: Range;
  
  /** 
   * Optional: Specific range within the target node.
   */
  targetRange?: Range;

  category: EdgeCategory;
  relationType: EdgeType;
  
  /** The specific word triggering this relation (e.g. "But") */
  connectiveWord?: string;
  
  /** Confidence score of the relationship (0.0 - 1.0) */
  confidence: number;

  /** 
   * Strength of the relationship.
   * Useful for distinguishing "suggests" (WEAK) from "proves" (STRONG).
   */
  strength?: "WEAK" | "MODERATE" | "STRONG";
}

/**
 * The root object exchanged via JSON-RPC.
 */
export interface SemanticGraph {
  docId: string;
  version: number;
  nodes: SemanticNode[];
  edges: SemanticEdge[];
  
  /** 
   * Review comments or potential logical flaws.
   * Maps to LSP Diagnostics.
   */
  reviewComments?: {
    nodeId: string;
    severity: "ERROR" | "WARNING" | "INFO";
    message: string;
  }[];
}
