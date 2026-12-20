import os
from pathlib import Path
import re

from openai import OpenAI


class QuestionAnswerWriter:
    """Ask fixed questions as a stream and save the completed answers."""

    BASE_URL = "http://127.0.0.1:47831/v1"
    MODEL = "inkling-2-mini-sq-10"
    API_KEY_ENV = "STRATA_API_KEY"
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

    def __init__(self, output_dir: Path | str = "output_streaming") -> None:
        api_key = os.environ.get(self.API_KEY_ENV)
        if not api_key:
            raise RuntimeError(
                f"Set the {self.API_KEY_ENV} environment variable to your Strata API key."
            )

        self.client = OpenAI(
            base_url=self.BASE_URL,
            api_key=api_key,
            max_retries=1,
        )
        self.output_dir = Path(output_dir)

    def generate_all(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)

        for style, instructions in self.INSTRUCTIONS.items():
            for question in self.QUESTIONS:
                stream = self.client.responses.create(
                    model=self.MODEL,
                    instructions=instructions,
                    input=question,
                    stream=True,
                )
                answer_parts = []
                with stream:
                    for event in stream:
                        if event.type == "response.output_text.delta":
                            answer_parts.append(event.delta)

                output_path = self.output_dir / f"{style}_{self._slug(question)}.md"
                output_path.write_text(
                    f"# {question}\n\n"
                    f"**Instruction:** {instructions}\n\n"
                    f"## Answer\n\n{''.join(answer_parts)}\n",
                    encoding="utf-8",
                )
                print(f"Saved {output_path}")

    @staticmethod
    def _slug(value: str) -> str:
        return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


if __name__ == "__main__":
    QuestionAnswerWriter().generate_all()
