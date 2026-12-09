from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model="gpt-6-luna",
    reasoning={
        "effort": "none"
    },
    input="Explain what Java Virtual Machine is."
)

print(response.output_text)
