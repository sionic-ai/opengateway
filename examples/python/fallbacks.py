from client import gateway

response = gateway().chat.completions.create(
    model="openai/gpt-5-mini",
    messages=[{"role": "user", "content": "Say hello in one sentence."}],
    extra_body={"extra": {"fallbacks": ["google/gemini-3.5-flash", "anthropic/claude-sonnet-4-6"]}},
)
print(f"{response.model}: {response.choices[0].message.content}")
