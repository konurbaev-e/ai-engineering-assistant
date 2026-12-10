import re
from typing import Any

import openai
from openai import OpenAI


MODEL = "gpt-6-luna"
INPUT_PRICE_PER_MILLION = 0.10
OUTPUT_PRICE_PER_MILLION = 0.50
KOTLIN_CODE = '''fun main() {
    println("Hello, world!")
}'''
HISTORY_PROMPT = (
    "Проанализируй этот простой код на Kotlin и объясни, как он работает:\n\n"
    f"```kotlin\n{KOTLIN_CODE}\n```"
)
FOLLOW_UP_QUESTION = (
    "Измени приведённый выше Hello World на функцию с параметром имени мира, "
    "чтобы программа печатала также переданное имя мира. Покажи полный код на Kotlin."
)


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


def usage_value(response: object, field: str) -> int:
    usage = response.usage
    return getattr(usage, field, 0) if usage is not None else 0


def quality_checks(answer: str) -> tuple[bool, bool, bool]:
    code_match = re.search(r"```(?:kotlin)?\s*(.*?)```", answer, re.DOTALL | re.IGNORECASE)
    code = code_match.group(1) if code_match else answer
    functions = re.findall(
        r"\bfun\s+(\w+)\s*\(([^)]*)\)\s*\{(.*?)\}",
        code,
        re.DOTALL,
    )
    functions_with_parameters = [
        (name, params, body)
        for name, params, body in functions
        if ":" in params
    ]
    has_function_parameter = bool(functions_with_parameters)
    prints_parameter = any(
        re.search(rf"\b{re.escape(parameter)}\b", body)
        and "println" in body
        for _, params, body in functions_with_parameters
        for parameter in re.findall(r"\b(\w+)\s*:", params)
    )
    return bool(code_match), has_function_parameter, prints_parameter


def main() -> None:
    client = OpenAI()
    request_settings = {"model": MODEL, "reasoning": {"effort": "none"}}

    # Create the text dialog shared by B and C. B will serialize its visible text;
    # C will continue the server-side Response chain by ID.
    context_response = create_response(
        client,
        **request_settings,
        input=HISTORY_PROMPT,
    )
    print("=== Общая история для B и C: ответ на анализ Kotlin ===")
    print(context_response.output_text)
    print(
        "Токены подготовки контекста (отдельно, не включены в B/C): "
        f"input={usage_value(context_response, 'input_tokens')}, "
        f"output={usage_value(context_response, 'output_tokens')}"
    )

    # A: ask the same follow-up without sending any prior conversation.
    result_a = create_response(
        client,
        **request_settings,
        input=FOLLOW_UP_QUESTION,
    )

    # B: manually send the user/assistant text from the dialog that produced context_response.
    manual_history = [
        {"role": "user", "content": HISTORY_PROMPT},
        {"role": "assistant", "content": context_response.output_text},
        {"role": "user", "content": FOLLOW_UP_QUESTION},
    ]
    result_b = create_response(
        client,
        **request_settings,
        input=manual_history,
    )

    # C: send the same follow-up and let the API continue the shared history.
    result_c = create_response(
        client,
        **request_settings,
        input=FOLLOW_UP_QUESTION,
        previous_response_id=context_response.id,
    )

    results = {"A — только вопрос": result_a, "B — история вручную": result_b, "C — previous_response_id": result_c}
    print("\n=== Ответы ===")
    for label, response in results.items():
        print(f"\n--- {label} ---\n{response.output_text}")

    print("\n=== Сравнение usage и стоимости (USD) ===")
    print(f"{'Сценарий':34} {'input':>10} {'output':>10} {'cost':>14}")
    for label, response in results.items():
        input_tokens = usage_value(response, "input_tokens")
        output_tokens = usage_value(response, "output_tokens")
        cost = calculate_cost(
            input_tokens,
            output_tokens,
            INPUT_PRICE_PER_MILLION,
            OUTPUT_PRICE_PER_MILLION,
        )
        print(f"{label:34} {input_tokens:>10} {output_tokens:>10} ${cost:>13.8f}")

    print("\n=== Простая проверка качества ответа ===")
    print("Критерии: есть Kotlin code fence; функция имеет параметр; функция печатает параметр.")
    for label, response in results.items():
        checks = quality_checks(response.output_text)
        marks = " / ".join("да" if passed else "нет" for passed in checks)
        print(f"{label}: {marks}")

    print("\n=== Интерпретация и удобство управления историей ===")
    print("B и C сопоставляют способы продолжить этот текстовый диалог; они не гарантируют идентичность всего сохранённого состояния Response.")
    print("При использовании инструментов или промежуточных элементов серверная цепочка может содержать состояние, которого нет в ручной передаче текста.")
    print("A: проще всего, но модель не видит исходный код и предыдущий анализ.")
    print("B: приложение само хранит и сериализует историю; легко редактировать, но нужно передавать её заново.")
    print("C: короче запрос и проще продолжать диалог; нужно хранить response ID и учитывать жизненный цикл цепочки.")
    print("Сравнивайте input_tokens по фактическому usage: previous_response_id сам по себе не гарантирует экономию токенов.")


if __name__ == "__main__":
    main()
