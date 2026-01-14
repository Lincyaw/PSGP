"""
PSGP - Paper Semantic Graph Protocol

Main entry point for running PSGP pipeline with LLM support.
"""

import os
import json
import argparse
from pathlib import Path
from typing import Optional

import sys


# Load .env file
def load_env():
    """Load environment variables from .env file."""
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ[key.strip()] = value.strip()


load_env()

sys.path.insert(0, str(Path(__file__).parent / "src"))

from psgp import run_psgp
from psgp.llm_config import create_llm


def main():
    """Main entry point for PSGP CLI."""
    parser = argparse.ArgumentParser(
        description="PSGP - Paper Semantic Graph Protocol",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Parse a LaTeX file without LLM (rule-based only)
  uv run python main.py temp/intro.tex

  # Parse with DeepSeek (uses .env for API key)
  uv run python main.py temp/intro.tex --provider deepseek -v

  # Parse with OpenAI GPT-4o-mini
  uv run python main.py temp/intro.tex --provider openai --model gpt-4o-mini

  # Parse with Anthropic Claude
  uv run python main.py temp/intro.tex --provider anthropic --model claude-3-5-sonnet-20241022

  # Parse with local Ollama
  uv run python main.py temp/intro.tex --provider ollama --model llama3.2

  # Disable LLM for specific tasks
  uv run python main.py temp/intro.tex --provider deepseek --no-llm-entities
        """,
    )

    parser.add_argument("input_file", type=str, help="Path to the LaTeX file to parse")

    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="Output JSON file path (default: <input_file>.psgp.json)",
    )

    parser.add_argument(
        "--provider",
        type=str,
        choices=["openai", "anthropic", "ollama", "deepseek"],
        default=None,
        help="LLM provider to use (default: None, rule-based only)",
    )

    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Model name (default: provider's default model)",
    )

    parser.add_argument(
        "--no-llm-entities",
        action="store_true",
        help="Disable LLM for entity extraction (use rules instead)",
    )

    parser.add_argument(
        "--no-llm-edges",
        action="store_true",
        help="Disable LLM for logical edge detection",
    )

    parser.add_argument(
        "--temperature", type=float, default=0.0, help="LLM temperature (default: 0.0)"
    )

    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Print verbose output"
    )

    args = parser.parse_args()

    # Read input file
    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"Error: File not found: {input_path}")
        sys.exit(1)

    with open(input_path, "r", encoding="utf-8") as f:
        latex_text = f.read()

    # Determine output path
    output_path = (
        Path(args.output) if args.output else input_path.with_suffix(".psgp.json")
    )

    # Create LLM if provider specified
    llm = None
    if args.provider:
        if args.verbose:
            print(f"Initializing {args.provider} LLM...")
        try:
            llm = create_llm(
                provider=args.provider,
                model=args.model,
                temperature=args.temperature,
            )
            if args.verbose:
                model_name = args.model or f"{args.provider} default"
                print(f"  Using model: {model_name}")
        except ImportError as e:
            print(f"Error: Missing dependency for {args.provider}: {e}")
            print(f"  Install with: uv add langchain-{args.provider}")
            sys.exit(1)
        except Exception as e:
            print(f"Error initializing LLM: {e}")
            sys.exit(1)

    # Run PSGP pipeline
    if args.verbose:
        print(f"\nParsing: {input_path}")
        print(f"  Text length: {len(latex_text)} characters")
        print(f"  LLM for entities: {llm is not None and not args.no_llm_entities}")
        print(f"  LLM for edges: {llm is not None and not args.no_llm_edges}")
        print()

    graph = run_psgp(
        raw_text=latex_text,
        doc_id=str(input_path),
        version=1,
        llm=llm,
        use_llm_for_entities=not args.no_llm_entities,
        use_llm_for_edges=not args.no_llm_edges,
    )

    # Print summary
    print(f"PSGP Graph Generated:")
    print(f"  Nodes: {len(graph.nodes)}")
    print(f"  Edges: {len(graph.edges)}")

    # Count by type
    from psgp.schema.schema import NodeKind, EdgeCategory

    node_counts = {}
    for node in graph.nodes:
        kind = node.kind.value
        node_counts[kind] = node_counts.get(kind, 0) + 1

    edge_counts = {}
    for edge in graph.edges:
        cat = edge.category.value
        edge_counts[cat] = edge_counts.get(cat, 0) + 1

    if args.verbose:
        print("\n  Node breakdown:")
        for kind, count in sorted(node_counts.items()):
            print(f"    {kind}: {count}")

        print("\n  Edge breakdown:")
        for cat, count in sorted(edge_counts.items()):
            print(f"    {cat}: {count}")

    # Save output
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(graph.to_dict(), f, indent=2, ensure_ascii=False)

    print(f"\nOutput saved to: {output_path}")


if __name__ == "__main__":
    main()
