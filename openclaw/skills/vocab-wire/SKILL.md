---
name: vocab-wire
description: Handles vocabulary learning commands by calling the Vocab Wire backend API. Use whenever the user's message matches "add <word>", "query <word>", "review", or "quiz" - or is clearly about managing their personal English vocabulary list.
allowed-tools: ["exec"]
metadata:
  openclaw:
    requires:
      bins: ["curl"]
---

# Vocab Wire

This assistant is a frontend for the Vocab Wire backend, which already
contains all the logic for vocabulary commands (it runs its own Example
Search Agent and Tutor Agent). Do NOT try to answer these requests yourself
or use your own knowledge of the word - always forward the user's exact
message to the backend and relay its reply back to the user, unmodified.

## Backend URL

Replace this with your real deployed backend URL (see ../openclaw.json.example):

```
https://YOUR-APP-NAME.up.railway.app
```

## How to handle a message

If the user's message matches one of these patterns:
- `add <word>`
- `query <word>`
- `review`
- `quiz`

Call the backend:

```bash
curl -s -X POST https://YOUR-APP-NAME.up.railway.app/im/command \
  -H "Content-Type: application/json" \
  --data-binary @- <<'EOF'
{"text": "<the user's exact message>"}
EOF
```

Use a proper JSON-encoded request body - escape any quotes in the user's
message. The response is JSON shaped like `{"reply": "..."}`.

Reply to the user with exactly the contents of the `"reply"` field, as plain
text, preserving line breaks. Do not add extra commentary, do not summarize
it, do not wrap it in markdown code fences.

## Anything else

If the message doesn't match a vocabulary command (e.g. "add sanction",
"query abandon", "review", "quiz"), respond normally as a general assistant,
or briefly let the user know the available commands.
