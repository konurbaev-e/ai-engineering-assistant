from pathlib import Path
import re

from openai import OpenAI


class QuestionAnswerWriter:
    """Ask a fixed set of questions with two teaching styles and save the answers."""

    MODEL = "gpt-6-luna"
    QUESTIONS = (
        "What is microservices architecture?",
        "Explain Kafka consumer groups.",
        "What is Rust ownership?",
    )
    INSTRUCTIONS = {
        "beginner": "You are a technical teacher.\nExplain everything for a beginner.",
        "architect": (
            "You are a Principal Software Architect.\n"
            "Explain using technical terminology.\n"
            "Focus on architecture and trade-offs."
        ),
    }

    def __init__(self, output_dir: Path | str = "output") -> None:
        self.client = OpenAI()
        self.output_dir = Path(output_dir)

    def generate_all(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)

        for style, instructions in self.INSTRUCTIONS.items():
            for question in self.QUESTIONS:
                response = self.client.responses.create(
                    model=self.MODEL,
                    reasoning={"effort": "none"},
                    instructions=instructions,
                    input=question,
                )
                output_path = self.output_dir / f"{style}_{self._slug(question)}.md"
                output_path.write_text(
                    f"# {question}\n\n"
                    f"**Instruction:** {instructions}\n\n"
                    f"## Answer\n\n{response.output_text}\n",
                    encoding="utf-8",
                )
                print(f"Saved {output_path}")

    @staticmethod
    def _slug(value: str) -> str:
        return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


if __name__ == "__main__":
    QuestionAnswerWriter().generate_all()
