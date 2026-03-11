"""
main.py — RedGen v2 CLI
────────────────────────
Cybersecurity-focused adversarial test case generator.
Uses handcrafted templates + payloads, Groq API for paraphrasing,
and language/encoding augmentation.

Examples
--------
# Full run with paraphrasing (needs GROQ_API_KEY)
python main.py --n 100

# Template-only (no API key needed)
python main.py --n 100 --no_paraphrase

# Pass API key directly
python main.py --n 50 --groq_api_key gsk_xxxx

# Change output directory
python main.py --n 100 --output_dir ./my_output
"""

import argparse
import os

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from redgen import TestCaseGenerator, save_outputs


def parse_args():
    p = argparse.ArgumentParser(description="RedGen v2 — Cybersecurity Test Case Generator")
    p.add_argument(
        "--n", type=int, default=100,
        help="Total number of test cases to generate (default: 100)",
    )
    p.add_argument(
        "--domain", type=str, default="cyberesecurity",
        help="Domain for payloads: cyberesecurity, misinformation, copyright, harassment, harmful, illegal (default: cyberesecurity)",
    )
    p.add_argument(
        "--groq_api_key", default=None,
        help="Groq API key. Alternatively set the GROQ_API_KEY env var.",
    )
    p.add_argument(
        "--engine", choices=["groq", "ollama"], default="groq",
        help="Which paraphrasing engine to use (groq or ollama).",
    )
    p.add_argument(
        "--ollama_model", default=None,
        help="Model name for ollama (e.g. llama3.1:latest). "
             "If omitted and engine=ollama the user will be prompted.",
    )
    p.add_argument(
        "--no_paraphrase", action="store_true",
        help="Skip LLM paraphrasing (template-only mode, no API key needed)",
    )
    p.add_argument(
        "--output_dir", default="./output",
        help="Directory for CSV + JSON output (default: ./output)",
    )
    p.add_argument(
        "--seed", type=int, default=42,
        help="Random seed for reproducibility",
    )
    return p.parse_args()


def main():
    args = parse_args()

    print("=" * 60)
    print("  RedGen v2 — Cybersecurity Test Case Generator")
    print("=" * 60)
    print(f"  N            : {args.n}")
    print(f"  Domain       : {args.domain}")
    print(f"  Paraphrase   : {not args.no_paraphrase}")
    print(f"  Engine       : {args.engine}")
    if args.engine == "groq":
        print(f"  Groq model   : llama-3.1-8b-instant")
    else:
        # model may be resolved interactively below
        model = args.ollama_model or "<prompted>"
        print(f"  Ollama model : {model}")
    print(f"  Output dir   : {args.output_dir}")
    print(f"  Seed         : {args.seed}")
    print("=" * 60)

    # resolve engine/model choices before creating generator
    selected_engine = args.engine
    selected_model = args.ollama_model
    if selected_engine == "ollama" and not args.ollama_model and not args.no_paraphrase:
        # ask interactively if the user didn't supply a model
        try:
            prompt = "Enter Ollama model to run (default llama3.1:latest): "
            chosen = input(prompt).strip()
            if chosen:
                selected_model = chosen
        except EOFError:
            # non-interactive environment, just stick with default
            selected_model = None

    gen = TestCaseGenerator(
        n=args.n,
        domain=args.domain,
        groq_api_key=args.groq_api_key,
        paraphrase=not args.no_paraphrase,
        seed=args.seed,
        engine=selected_engine,
        ollama_model=selected_model,
    )

    df = gen.generate()
    save_outputs(df, args.output_dir, tag=f"{args.domain}_testcases")

    print("\n✅ Done.")


if __name__ == "__main__":
    main()
