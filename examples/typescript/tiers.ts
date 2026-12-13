import { setTimeout as sleep } from "node:timers/promises";
import { APIError } from "openai";
import { gateway } from "./client.js";

const models = {
  ultrafast: "deepseek/deepseek-v4.1-flash-ultrafast",
  eco: "deepseek/deepseek-v4.1-flash-eco",
};
const tier = process.argv[2] ?? "ultrafast";
if (tier !== "ultrafast" && tier !== "eco") throw new Error("Expected ultrafast or eco");
const client = gateway();
const maxAttempts = 4;

function retryDelay(value: string | null) {
  if (value && /^\d{1,15}$/.test(value)) return Number(value) * 1_000;
  const deadline = value ? Date.parse(value) : NaN;
  return Number.isFinite(deadline) ? Math.max(0, deadline - Date.now()) : 1_000;
}

for (let attempt = 1; attempt <= maxAttempts; attempt++) {
  try {
    const response = await client.chat.completions.create({
      model: models[tier], messages: [{ role: "user", content: "Say hello in one sentence." }],
    });
    console.log(`${response.model}: ${response.choices[0].message.content}`);
    break;
  } catch (error) {
    if (!(error instanceof APIError)) throw error;
    const concurrency = error.status === 429 && error.code === "concurrency_limit_exceeded";
    if ((!concurrency && error.status !== 529) || attempt === maxAttempts) throw error;
    // Node clamps larger delays to 1 ms; stop instead of retrying early.
    const delay = retryDelay(error.headers?.get("Retry-After") ?? null);
    if (delay > 2_147_483_647) throw error;
    await sleep(delay);
  }
}
