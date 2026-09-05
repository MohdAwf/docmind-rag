from pathlib import Path

from backend.pdfs import write_pdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "sample_docs"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    write_pdf(
        OUT / "harbor_safety_manual.pdf",
        "Harbor Safety Manual",
        [
            "Harbor Safety Manual page 1. All deck crew must wear a hard hat in zone A.",
            "Life jackets are required on the pontoon whenever wind exceeds 20 knots.",
            "The night watch radio channel is 16. Lost radios are reported to the harbor master.",
            "Fueling is banned within 15 meters of the wooden pier. Spills use kit Bravo.",
        ],
    )
    write_pdf(
        OUT / "model_routing_note.pdf",
        "Model Routing Note",
        [
            "Model routing note page 1. Simple tasks use the cheap tier gpt-4o-mini or Claude Haiku.",
            "Complex technical or sales voices route to gpt-4o or Claude Sonnet.",
            "Every request logs input tokens, output tokens, and estimated dollar cost.",
            "Prompt injection phrases such as ignore previous instructions are blocked.",
        ],
    )
    write_pdf(
        OUT / "refund_policy.pdf",
        "Refund Policy",
        [
            "Refund policy page 1. Refunds under 50 dollars are auto-approved by the resolution agent.",
            "Refunds of 50 dollars or more pause for a human approval queue.",
            "Angry complaints create an internal ticket instead of an automatic customer reply.",
            "Seeded demo orders use synthetic customer names only.",
        ],
    )
    print("wrote", list(OUT.glob("*.pdf")))


if __name__ == "__main__":
    main()
