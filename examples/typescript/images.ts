import { writeFile } from "node:fs/promises";
import { gateway } from "./client.js";

const response = await gateway().images.generate({
  model: "openai/gpt-image-2.6-flare",
  prompt: "A small red cube on a white background.",
  size: "1024x1024",
});
const encoded = response.data?.[0]?.b64_json;
if (!encoded) throw new Error("Expected a base64 image");
const output = process.argv[2] ?? "cube.png";
await writeFile(output, Buffer.from(encoded, "base64"));
console.log(output);
