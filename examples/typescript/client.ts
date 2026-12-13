import OpenAI from "openai";

export function gateway() {
  const baseURL = process.env.OPENGATEWAY_BASE_URL || "https://apis.opengateway.ai/v1";
  const url = new URL(baseURL);
  const apiKey = process.env.OPENGATEWAY_API_KEY ||
    (url.protocol === "http:" && url.hostname === "127.0.0.1" ? "mock-only" : undefined);
  if (!apiKey) throw new Error("Set OPENGATEWAY_API_KEY for a non-mock endpoint");
  return new OpenAI({ baseURL, apiKey, maxRetries: 0, timeout: 120_000 });
}
