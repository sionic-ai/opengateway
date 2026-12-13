from client import gateway

# The SDK has no Decisions resource; use its generic POST method.
response = gateway().post(
    "/decisions",
    cast_to=object,
    body={
        "model": "sionic-ai/decider-4b",
        "state": {"ticket": "The checkout page is blank after I click Pay."},
        "questions": {
            "team": {
                "type": "choice",
                "instructions": "Which team should own `ticket`?",
                "criteria": {"payments": "Checkout or payment issues", "account": "Login or profile issues"},
            },
        },
    },
)
print(response["answers"]["team"]["choice"])
