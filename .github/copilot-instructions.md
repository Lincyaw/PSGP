# PSGP Project - Copilot Instructions

## Project Overview

**PSGP (Paper Semantic Graph Protocol) v1.0** is a protocol for representing the logical and rhetorical structure of scientific papers. This project defines a set of TypeScript schemas that can automatically generate type-safe code in multiple programming languages through quicktype.

## Schema Structure

Core file: [schema.ts](../schema.ts)

### 1. Enumerations (Controlled Vocabulary)

- **NodeKind**: Node types, divided into three layers
  - L0 Structure Layer: SECTION, PARAGRAPH, LIST_ITEM
  - L1 Atomic Semantic Layer: SENTENCE, MATH_BLOCK, FIGURE_CAPTION, CODE_BLOCK, INLINE_CODE
  - L2 Asset Layer: FIGURE_IMAGE, TABLE_DATA, BIB_ENTRY

- **EdgeCategory**: Edge classification
  - RHETORICAL: Rhetorical flow (source → previous context)
  - LOGICAL: Argumentation (evidence → conclusion)
  - REFERENCE: Linking (mention → entity)

- **EdgeType**: Specific relationship types (18 types), including:
  - Rhetorical: CONTRASTS, ELABORATES, FOLLOWS, SUMMARIZES, etc.
  - Logical: SUPPORTS, MOTIVATES, VALIDATES, CONTRADICTS, etc.
  - Reference: REFERS_TO, VISUALIZES, CITES, DEFINES

### 2. Core Data Types

- **Position & Range**: Document position locator (line number, character offset)
- **Entity**: Named entities (METHOD, METRIC, VARIABLE, DATASET, etc.)
- **NodeMetadata**: Type-safe node metadata (union type)
- **SemanticNode**: Semantic graph node
- **SemanticEdge**: Semantic graph edge (includes confidence, connective words, etc.)
- **SemanticGraph**: Root object (includes nodes, edges, review comments)

### Usage

```bash
# Generate Python code
npx quicktype schema.ts -o output.py --lang python

# Generate Go code
npx quicktype schema.ts -o output.go --lang go

# Generate Java code
npx quicktype schema.ts -o Output.java --lang java

# Other supported languages
npx quicktype schema.ts -o output.{cs|cpp|rust|swift|kotlin|...}
```
