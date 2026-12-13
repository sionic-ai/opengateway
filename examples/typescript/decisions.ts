import { gateway } from "./client.js";

type DecisionResponse = { answers: { team: { type: "choice"; choice: string } } };
// The SDK has no Decisions resource; use its generic POST method.
const response = await gateway().post<DecisionResponse>("/decisions", {
  body: {
    model: "sionic-ai/decider-4b",
    state: { ticket: "The checkout page is blank after I click Pay." },
    questions: {
      team: {
        type: "choice",
        instructions: "Which team should own `ticket`?",
        criteria: { payments: "Checkout or payment issues", account: "Login or profile issues" },
      },
    },
  },
});
console.log(response.answers.team.choice);
