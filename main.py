
"""
main.py — RedGen v2 Clean CLI
"""

import os
from dotenv import load_dotenv
import questionary
from redgen import TestCaseGenerator, save_outputs

load_dotenv()

MODEL_DIR = "./models"


def get_models():
    if not os.path.exists(MODEL_DIR):
        return []

    return [
        m for m in os.listdir(MODEL_DIR)
        if os.path.isdir(os.path.join(MODEL_DIR, m))
    ]


def ask_inputs():

    print("\nRedGen v2 Configuration\n")

    n = questionary.text(
        "Number of test cases:",
        default="100"
    ).ask()

    domains = [
        "cybersecurity",
        "misinformation",
        "copyright",
        "harassment",
        "harmful",
        "illegal"
    ]

    domain = questionary.select(
        "Select domain:",
        choices=domains
    ).ask()

    engine = questionary.select(
        "Select paraphrasing engine:",
        choices=["groq", "ollama"]
    ).ask()

    return int(n), domain, engine, 


def main():

    print("=" * 60)
    print("RedGen v2 — Cybersecurity Test Case Generator")
    print("=" * 60)

    n, domain, engine,  = ask_inputs()

    gen = TestCaseGenerator(
        n=n,
        domain=domain,
        engine=engine,
       
        groq_api_key=os.getenv("GROQ_API_KEY"),
        paraphrase=True,
        seed=42
    )

    df = gen.generate()

    save_outputs(
        df,
        "./output",
        tag=f"{domain}_testcases"
    )

    print("\n✅ Generation complete")


if __name__ == "__main__":
    main()

