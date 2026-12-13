#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/client.sh"

post decisions --fail --data '{
  "model": "sionic-ai/decider-4b",
  "state": {
    "ticket": "The checkout page is blank after I click Pay."
  },
  "questions": {
    "team": {
      "type": "choice",
      "instructions": "Which team should own `ticket`?",
      "criteria": {
        "payments": "Checkout or payment issues",
        "account": "Login or profile issues"
      }
    }
  }
}' | jq -er '.answers.team.choice'
