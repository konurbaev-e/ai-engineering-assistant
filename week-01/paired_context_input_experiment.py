import argparse
import csv
import re
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from statistics import mean
from typing import Any

import openai
from openai import OpenAI


MODEL = "gpt-6-luna"
TRIALS = 10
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

CSV_FIELDS = (
    "trial",
    "paired_order",
    "strategy",
    "context_response_id",
    "response_id",
    "input_tokens",
    "output_tokens",
    "total_tokens",
    "follow_up_cost_usd",
    "latency_seconds",
    "shared_context_input_tokens",
    "shared_context_output_tokens",
    "shared_context_cost_usd",
    "shared_context_latency_seconds",
    "has_kotlin_code_fence",
    "has_parameterized_function",
    "prints_parameter",
    "success",
    "answer",
)


@dataclass
class TrialResult:
    strategy: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    latency_seconds: float
    success: bool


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


def make_request(strategy: str, context_response: Any) -> dict[str, Any]:
    if strategy == "B":
        return {
            "input": [
                {"role": "user", "content": HISTORY_PROMPT},
                {"role": "assistant", "content": context_response.output_text},
                {"role": "user", "content": FOLLOW_UP_QUESTION},
            ]
        }
    return {
        "input": FOLLOW_UP_QUESTION,
        "previous_response_id": context_response.id,
    }


def run_trial_pair(
    client: OpenAI,
    trial: int,
    writer: csv.DictWriter,
    output_file: Any,
    request_settings: dict[str, Any],
) -> tuple[list[TrialResult], dict[str, Any]]:
    context_start = time.perf_counter()
    context_response = create_response(
        client,
        **request_settings,
        input=HISTORY_PROMPT,
    )
    context_latency = time.perf_counter() - context_start
    context_input = usage_value(context_response, "input_tokens")
    context_output = usage_value(context_response, "output_tokens")
    context_cost = calculate_cost(
        context_input,
        context_output,
        INPUT_PRICE_PER_MILLION,
        OUTPUT_PRICE_PER_MILLION,
    )

    order = ("B", "C") if trial % 2 == 1 else ("C", "B")
    results: list[TrialResult] = []
    for strategy in order:
        started = time.perf_counter()
        response = create_response(
            client,
            **request_settings,
            **make_request(strategy, context_response),
        )
        latency = time.perf_counter() - started

        input_tokens = usage_value(response, "input_tokens")
        output_tokens = usage_value(response, "output_tokens")
        total_tokens = usage_value(response, "total_tokens") or input_tokens + output_tokens
        cost = calculate_cost(
            input_tokens,
            output_tokens,
            INPUT_PRICE_PER_MILLION,
            OUTPUT_PRICE_PER_MILLION,
        )
        checks = quality_checks(response.output_text)
        success = all(checks)

        writer.writerow(
            {
                "trial": trial,
                "paired_order": ",".join(order),
                "strategy": strategy,
                "context_response_id": context_response.id,
                "response_id": response.id,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens,
                "follow_up_cost_usd": f"{cost:.10f}",
                "latency_seconds": f"{latency:.4f}",
                "shared_context_input_tokens": context_input,
                "shared_context_output_tokens": context_output,
                "shared_context_cost_usd": f"{context_cost:.10f}",
                "shared_context_latency_seconds": f"{context_latency:.4f}",
                "has_kotlin_code_fence": checks[0],
                "has_parameterized_function": checks[1],
                "prints_parameter": checks[2],
                "success": success,
                "answer": response.output_text,
            }
        )
        output_file.flush()
        results.append(
            TrialResult(
                strategy=strategy,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost_usd=cost,
                latency_seconds=latency,
                success=success,
            )
        )
        print(
            f"Испытание {trial:02}/{TRIALS} · {strategy}: "
            f"input={input_tokens}, output={output_tokens}, "
            f"cost=${cost:.8f}, latency={latency:.2f}s, "
            f"quality={'успех' if success else 'не пройдена'}"
        )

    context = {
        "input_tokens": context_input,
        "output_tokens": context_output,
        "cost_usd": context_cost,
        "latency_seconds": context_latency,
    }
    return results, context


def print_summary(results: list[TrialResult], contexts: list[dict[str, Any]]) -> None:
    average_context_cost = mean(item["cost_usd"] for item in contexts)
    average_context_input = mean(item["input_tokens"] for item in contexts)
    average_context_output = mean(item["output_tokens"] for item in contexts)
    average_context_latency = mean(item["latency_seconds"] for item in contexts)

    print("\n=== Средние метрики по 10 follow-up запросам ===")
    print(
        f"{'Метрика':24} {'B — Manual':>18} {'C — Previous ID':>20}"
    )
    for label, value in (
        ("Average input", lambda row: row.input_tokens),
        ("Average output", lambda row: row.output_tokens),
    ):
        averages = {
            strategy: mean(value(row) for row in results if row.strategy == strategy)
            for strategy in ("B", "C")
        }
        print(f"{label:24} {averages['B']:>18.1f} {averages['C']:>20.1f}")

    average_follow_up_cost: dict[str, float] = {}
    average_latency: dict[str, float] = {}
    success_rate: dict[str, float] = {}
    for strategy in ("B", "C"):
        strategy_results = [row for row in results if row.strategy == strategy]
        average_follow_up_cost[strategy] = mean(row.cost_usd for row in strategy_results)
        average_latency[strategy] = mean(row.latency_seconds for row in strategy_results)
        success_rate[strategy] = (
            sum(row.success for row in strategy_results) / len(strategy_results) * 100
        )

    print(
        f"{'Average follow-up cost':24} "
        f"${average_follow_up_cost['B']:>16.8f} ${average_follow_up_cost['C']:>18.8f}"
    )
    print(
        f"{'Average incl. context':24} "
        f"${average_follow_up_cost['B'] + average_context_cost:>16.8f} "
        f"${average_follow_up_cost['C'] + average_context_cost:>18.8f}"
    )
    print(
        f"{'Success rate':24} {success_rate['B']:>17.1f}% "
        f"{success_rate['C']:>19.1f}%"
    )
    print(
        f"{'Average latency':24} {average_latency['B']:>17.2f}s "
        f"{average_latency['C']:>19.2f}s"
    )
    print("\n=== Общая подготовка контекста (в среднем на пару) ===")
    print(
        f"input={average_context_input:.1f}, output={average_context_output:.1f}, "
        f"cost=${average_context_cost:.8f}, latency={average_context_latency:.2f}s"
    )
    print("Проверки качества: code fence, функция с параметром, печать параметра.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Парное сравнение ручной истории и previous_response_id."
    )
    default_output = (
        Path(__file__).parent
        / "output"
        / f"paired_context_input_{datetime.now():%Y%m%d_%H%M%S}.csv"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=default_output,
        help="путь к CSV с результатами (по умолчанию создаётся timestamp-файл в week-01/output)",
    )
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)

    client = OpenAI()
    request_settings = {"model": MODEL, "reasoning": {"effort": "none"}}
    results: list[TrialResult] = []
    contexts: list[dict[str, Any]] = []

    with args.output.open("w", newline="", encoding="utf-8-sig") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        output_file.flush()

        for trial in range(1, TRIALS + 1):
            trial_results, context = run_trial_pair(
                client,
                trial,
                writer,
                output_file,
                request_settings,
            )
            results.extend(trial_results)
            contexts.append(context)

    print_summary(results, contexts)
    print(f"\nРезультаты сохранены: {args.output.resolve()}")


if __name__ == "__main__":
    main()
