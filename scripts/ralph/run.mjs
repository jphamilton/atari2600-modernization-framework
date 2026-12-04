import { Agent, CursorAgentError } from "@cursor/sdk";

const prompt = process.argv[2];
const apiKey = process.env.CURSOR_API_KEY;
const cwd = process.env.RALPH_CWD;
const model = process.env.RALPH_MODEL || "auto";

if (!prompt || !apiKey || !cwd) {
  console.error("ralph runner needs a prompt, CURSOR_API_KEY, and RALPH_CWD.");
  process.exit(1);
}

try {
  const result = await Agent.prompt(prompt, {
    apiKey,
    model: { id: model },
    local: {
      cwd,
      settingSources: ["project", "user"],
    },
  });

  if (result.result) {
    console.log(result.result);
  }

  if (result.status !== "finished") {
    const message = result.error?.message ?? result.status;
    console.error(`Agent run ${result.status}: ${message}`);
    process.exit(result.status === "error" ? 2 : 1);
  }
} catch (error) {
  if (error instanceof CursorAgentError) {
    console.error(`Agent did not start: ${error.message}`);
    process.exit(1);
  }

  throw error;
}
