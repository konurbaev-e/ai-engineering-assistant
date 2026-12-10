import argparse
import json
from typing import Any

import openai
from openai import OpenAI


MODEL = "gpt-6-luna"
INPUT_PRICE_PER_MILLION = 0.10
OUTPUT_PRICE_PER_MILLION = 0.50
KOTLIN_CODE = '''fun main() {
    println("Hello, world!")
}'''

TASKS = {
    "Русский": {
        "analyze": (
            "Проанализируй этот простой код на Kotlin и объясни, как он работает:\n\n"
            f"```kotlin\n{KOTLIN_CODE}\n```"
        ),
        "change": (
            "Измени приведенный выше Hello World на функцию с параметром имени мира, "
            "чтобы программа печатала также переданное имя мира. Покажи полный код на Kotlin."
        ),
    },
    "English": {
        "analyze": (
            "Analyze this simple Kotlin code and explain how it works:\n\n"
            f"```kotlin\n{KOTLIN_CODE}\n```"
        ),
        "change": (
            "Change the Hello World above into a function with a world name parameter, "
            "so the program also prints the supplied world name. Show the complete Kotlin code."
        ),
    },
}


def calculate_cost(
    input_tokens: int,
    output_tokens: int,
    input_price_per_million: float,
    output_price_per_million: float,
) -> float:
    return (
        input_tokens * input_price_per_million
        + output_tokens * output_price_per_million
    ) / 1_000_000


def create_response(client: OpenAI, **request: Any) -> Any:
    try:
        return client.responses.create(**request)
    except openai.APITimeoutError as exc:
        print(f"Таймаут при запросе к API: {exc}")
        raise
    except openai.RateLimitError as exc:
        print(f"Превышен лимит запросов или квота API: {exc}")
        raise
    except openai.APIConnectionError as exc:
        print(f"Ошибка соединения с API: {exc}")
        raise
    except openai.APIStatusError as exc:
        if exc.status_code == 402:
            print(f"Недостаточно средств на балансе API (HTTP {exc.status_code}): {exc}")
        else:
            print(f"Ошибка API (HTTP {exc.status_code}): {exc}")
        raise


def print_response_details(label: str, response: object, debug: bool = False) -> None:
    response_data = response.model_dump(mode="json")
    usage_data = response_data.get("usage")
    if debug:
        print(f"\n=== {label}: full response ===")
        print(json.dumps(response_data, ensure_ascii=False, indent=2))
    else:
        print(f"\n=== {label}: output_text ===")
        print(response.output_text)

    print(f"\n=== {label}: response.usage ===")
    print(json.dumps(usage_data, ensure_ascii=False, indent=2))


def token_count(response: object, field: str) -> int:
    usage = response.usage
    return getattr(usage, field, 0) if usage is not None else 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Анализ и изменение примера Kotlin Hello World.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--debug",
        dest="debug",
        action="store_true",
        help="печатать полный JSON-объект Response",
    )
    mode.add_argument(
        "--normal",
        dest="debug",
        action="store_false",
        help="печатать только текст ответа и usage (режим по умолчанию)",
    )
    parser.set_defaults(debug=False)
    args = parser.parse_args()

    client = OpenAI()

    for language, prompts in TASKS.items():
        print(f"\n######## {language} ########")
        analysis = create_response(
            client,
            model=MODEL,
            reasoning={"effort": "none"},
            input=prompts["analyze"],
        )
        print_response_details(f"{language} / анализ", analysis, debug=args.debug)

        revision = create_response(
            client,
            model=MODEL,
            reasoning={"effort": "none"},
            input=prompts["change"],
            previous_response_id=analysis.id,
        )
        print_response_details(f"{language} / изменение", revision, debug=args.debug)

        totals = {
            field: token_count(analysis, field) + token_count(revision, field)
            for field in ("input_tokens", "output_tokens", "total_tokens")
        }
        print(f"\n=== {language}: токены за оба запроса ===")
        print(json.dumps(totals, ensure_ascii=False, indent=2))
        cost = calculate_cost(
            input_tokens=totals["input_tokens"],
            output_tokens=totals["output_tokens"],
            input_price_per_million=INPUT_PRICE_PER_MILLION,
            output_price_per_million=OUTPUT_PRICE_PER_MILLION,
        )
        print(f"Оценочная стоимость ({MODEL}): ${cost:.8f} USD")


if __name__ == "__main__":
    main()
