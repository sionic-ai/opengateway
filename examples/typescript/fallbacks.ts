import { gateway } from "./client.js";

// The OpenAI JS SDK serializes this extension as part of the request body.
const extension = { extra: { fallbacks: ["google/gemini-3.5-flash", "anthropic/claude-sonnet-4-6"] } };
const response = await gateway().chat.completions.create({
  model: "openai/gpt-5-mini",
  messages: [{ role: "user", content: "Say hello in one sentence." }],
  ...extension,
});
console.log(`${response.model}: ${response.choices[0].message.content}`);
