/**
 * PSGP LSP Protocol v1.0
 * 
 * JSON-RPC methods and types for Paper Semantic Graph Protocol.
 * Extends standard LSP with custom methods for semantic graph operations.
 */

import { 
  SemanticGraph, 
  SemanticNode, 
  SemanticEdge, 
  Position, 
  Range,
  EdgeCategory,
  EdgeType 
} from './schema';

// ==========================================
// 1. Method Names (JSON-RPC Method Identifiers)
// ==========================================

export namespace PSGPMethods {
  // --- Requests ---
  /** Parse document and generate semantic graph */
  export const Parse = 'psgp/parse';
  /** Get the current semantic graph for a document */
  export const GetGraph = 'psgp/getGraph';
  /** Validate the semantic graph and return diagnostics */
  export const Validate = 'psgp/validate';
  /** Get the semantic node at a specific position */
  export const GetNodeAt = 'psgp/getNodeAt';
  /** Get all edges related to a specific node */
  export const GetRelatedEdges = 'psgp/getRelatedEdges';
  /** Get the argument chain leading to a node */
  export const GetArgumentChain = 'psgp/getArgumentChain';
  
  // --- Notifications ---
  /** Notification when semantic graph is updated */
  export const GraphUpdated = 'psgp/graphUpdated';
  /** Notification for parse progress */
  export const ParseProgress = 'psgp/parseProgress';
}

// ==========================================
// 2. Request Parameters
// ==========================================

/**
 * Text document identifier (follows LSP TextDocumentIdentifier)
 */
export interface TextDocumentIdentifier {
  uri: string;
}

/**
 * Parameters for psgp/parse request
 */
export interface ParseParams {
  /** The document to parse */
  textDocument: TextDocumentIdentifier;
  
  /** 
   * Optional: Only parse the specified range.
   * If omitted, parse the entire document.
   */
  range?: Range;
  
  /**
   * Whether to force a full re-parse, ignoring cache.
   * @default false
   */
  force?: boolean;
}

/**
 * Parameters for psgp/getGraph request
 */
export interface GetGraphParams {
  textDocument: TextDocumentIdentifier;
  
  /**
   * Optional: Filter to return only specific node kinds.
   */
  nodeKindFilter?: string[];
  
  /**
   * Optional: Filter to return only specific edge categories.
   */
  edgeCategoryFilter?: EdgeCategory[];
  
  /**
   * Optional: Minimum confidence threshold for edges.
   * Edges with confidence below this value will be excluded.
   */
  minConfidence?: number;
}

/**
 * Parameters for psgp/validate request
 */
export interface ValidateParams {
  textDocument: TextDocumentIdentifier;
  
  /**
   * Optional: Specific validation rules to run.
   * If omitted, run all enabled rules.
   */
  ruleIds?: string[];
  
  /**
   * Optional: Only validate the specified node IDs.
   */
  nodeIds?: string[];
}

/**
 * Parameters for psgp/getNodeAt request
 */
export interface GetNodeAtParams {
  textDocument: TextDocumentIdentifier;
  position: Position;
  
  /**
   * Whether to include ancestor nodes (parent chain).
   * @default false
   */
  includeAncestors?: boolean;
}

/**
 * Parameters for psgp/getRelatedEdges request
 */
export interface GetRelatedEdgesParams {
  textDocument: TextDocumentIdentifier;
  nodeId: string;
  
  /**
   * Direction of edges to retrieve.
   * - 'incoming': edges where this node is the target
   * - 'outgoing': edges where this node is the source
   * - 'both': all connected edges
   * @default 'both'
   */
  direction?: 'incoming' | 'outgoing' | 'both';
  
  /**
   * Optional: Filter by edge category.
   */
  categoryFilter?: EdgeCategory[];
  
  /**
   * Optional: Filter by edge type.
   */
  typeFilter?: EdgeType[];
}

/**
 * Parameters for psgp/getArgumentChain request
 */
export interface GetArgumentChainParams {
  textDocument: TextDocumentIdentifier;
  
  /** The target node to trace the argument chain to */
  nodeId: string;
  
  /**
   * Maximum depth to traverse.
   * @default 10
   */
  maxDepth?: number;
  
  /**
   * Edge types to follow when building the chain.
   * @default [SUPPORTS, VALIDATES, ENABLES, MOTIVATES]
   */
  followEdgeTypes?: EdgeType[];
}

// ==========================================
// 3. Response Types
// ==========================================

/**
 * Response for psgp/parse request
 */
export interface ParseResult {
  /** Whether parsing was successful */
  success: boolean;
  
  /** The generated semantic graph */
  graph?: SemanticGraph;
  
  /** Error message if parsing failed */
  error?: string;
  
  /** Parsing statistics */
  stats?: {
    nodeCount: number;
    edgeCount: number;
    parseTimeMs: number;
  };
}

/**
 * Response for psgp/getGraph request
 */
export interface GetGraphResult {
  graph: SemanticGraph;
  
  /** 
   * Whether the graph is complete or partial.
   * Partial if still parsing or if filters were applied.
   */
  isComplete: boolean;
}

/**
 * Severity levels for validation diagnostics
 */
export enum DiagnosticSeverity {
  Error = 1,
  Warning = 2,
  Information = 3,
  Hint = 4
}

/**
 * A validation diagnostic (compatible with LSP Diagnostic)
 */
export interface PSGPDiagnostic {
  /** The range at which the diagnostic applies */
  range: Range;
  
  /** The diagnostic's severity */
  severity: DiagnosticSeverity;
  
  /** A human-readable message */
  message: string;
  
  /** The diagnostic's code (rule ID) */
  code: string;
  
  /** Source identifier */
  source: 'psgp';
  
  /** Related node ID */
  nodeId?: string;
  
  /** Related edge IDs */
  relatedEdgeIds?: string[];
  
  /** 
   * Suggested fixes, if available.
   * Maps to LSP CodeAction.
   */
  suggestedFixes?: SuggestedFix[];
}

/**
 * A suggested fix for a diagnostic
 */
export interface SuggestedFix {
  title: string;
  
  /** 
   * The kind of fix.
   * 'quickfix' for automatic fixes, 'refactor' for structural changes.
   */
  kind: 'quickfix' | 'refactor';
  
  /** Text edits to apply */
  edits?: TextEdit[];
  
  /** 
   * If true, this fix requires user interaction 
   * (e.g., adding missing evidence).
   */
  requiresUserInput?: boolean;
}

export interface TextEdit {
  range: Range;
  newText: string;
}

/**
 * Response for psgp/validate request
 */
export interface ValidateResult {
  /** List of diagnostics found */
  diagnostics: PSGPDiagnostic[];
  
  /** Summary statistics */
  summary: {
    errorCount: number;
    warningCount: number;
    infoCount: number;
  };
  
  /** Whether validation completed successfully */
  success: boolean;
}

/**
 * Response for psgp/getNodeAt request
 */
export interface GetNodeAtResult {
  /** The node at the specified position, or null if none */
  node: SemanticNode | null;
  
  /** 
   * Ancestor chain from root to parent, if includeAncestors was true.
   * Ordered from root (first) to immediate parent (last).
   */
  ancestors?: SemanticNode[];
}

/**
 * Response for psgp/getRelatedEdges request
 */
export interface GetRelatedEdgesResult {
  /** Edges where this node is the source */
  outgoing: SemanticEdge[];
  
  /** Edges where this node is the target */
  incoming: SemanticEdge[];
  
  /** 
   * Related nodes referenced by the edges.
   * Map from node ID to node.
   */
  relatedNodes: Record<string, SemanticNode>;
}

/**
 * A step in the argument chain
 */
export interface ArgumentChainStep {
  node: SemanticNode;
  edge?: SemanticEdge;
  depth: number;
}

/**
 * Response for psgp/getArgumentChain request
 */
export interface GetArgumentChainResult {
  /** 
   * The argument chain as a list of steps.
   * First element is the root/premise, last is the target node.
   */
  chain: ArgumentChainStep[];
  
  /** 
   * Alternative branches in the argument.
   * Useful when multiple evidence sources support the same claim.
   */
  branches?: ArgumentChainStep[][];
  
  /** 
   * Weakest link in the chain (lowest confidence edge).
   */
  weakestLink?: {
    edge: SemanticEdge;
    confidence: number;
  };
}

// ==========================================
// 4. Notification Types
// ==========================================

/**
 * Notification: psgp/graphUpdated
 * Sent when the semantic graph for a document has been updated.
 */
export interface GraphUpdatedParams {
  textDocument: TextDocumentIdentifier;
  
  /** The new version number of the graph */
  version: number;
  
  /** 
   * Type of update.
   * - 'full': Complete graph replacement
   * - 'incremental': Partial update
   */
  updateType: 'full' | 'incremental';
  
  /** 
   * For incremental updates, the IDs of added/modified/removed nodes.
   */
  changes?: {
    addedNodeIds: string[];
    modifiedNodeIds: string[];
    removedNodeIds: string[];
    addedEdgeIds: string[];
    modifiedEdgeIds: string[];
    removedEdgeIds: string[];
  };
}

/**
 * Parse progress state
 */
export enum ParseProgressKind {
  Started = 'started',
  Parsing = 'parsing',
  BuildingNodes = 'buildingNodes',
  BuildingEdges = 'buildingEdges',
  Validating = 'validating',
  Completed = 'completed',
  Failed = 'failed'
}

/**
 * Notification: psgp/parseProgress
 * Sent to report progress during document parsing.
 */
export interface ParseProgressParams {
  textDocument: TextDocumentIdentifier;
  
  /** Current progress state */
  kind: ParseProgressKind;
  
  /** 
   * Progress percentage (0-100).
   * May be undefined if progress is indeterminate.
   */
  percentage?: number;
  
  /** Human-readable message */
  message?: string;
  
  /** 
   * Partial results available so far.
   * Useful for streaming UI updates.
   */
  partialResult?: {
    nodeCount: number;
    edgeCount: number;
  };
}

// ==========================================
// 5. Server Capabilities
// ==========================================

/**
 * PSGP-specific server capabilities.
 * Advertised in InitializeResult.capabilities.experimental.psgp
 */
export interface PSGPServerCapabilities {
  /** Supports psgp/parse */
  parseProvider: boolean;
  
  /** Supports psgp/getGraph */
  graphProvider: boolean;
  
  /** Supports psgp/validate */
  validateProvider: boolean;
  
  /** Supports psgp/getNodeAt */
  nodeAtProvider: boolean;
  
  /** Supports psgp/getRelatedEdges */
  relatedEdgesProvider: boolean;
  
  /** Supports psgp/getArgumentChain */
  argumentChainProvider: boolean;
  
  /** Supports incremental graph updates */
  incrementalUpdates: boolean;
  
  /** Supports progress notifications */
  progressNotifications: boolean;
  
  /** List of supported validation rule IDs */
  supportedValidationRules: string[];
  
  /** Supported document formats */
  supportedFormats: ('latex' | 'markdown' | 'plaintext')[];
}

/**
 * Client capabilities for PSGP.
 * Sent in InitializeParams.capabilities.experimental.psgp
 */
export interface PSGPClientCapabilities {
  /** Client supports graphUpdated notifications */
  graphUpdatedNotification: boolean;
  
  /** Client supports parseProgress notifications */
  parseProgressNotification: boolean;
  
  /** Client supports streaming partial results */
  streamingSupport: boolean;
}
