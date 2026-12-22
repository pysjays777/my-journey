[← Back to portfolio](../README.md)

# Support triage: concept demo

![A made-up day of chat: messages, analyses and tickets](docs/triage-day.png)

Customers write in bursts: "hi", then an order number, then the real problem. This pipeline waits for each burst to finish, analyses it once, and opens one ticket per real problem, marked urgent when it should be. A side project, rebuilt here with made-up chats.

## How it works

1. **Debounce.** Each conversation waits 30 seconds after its last message, but never more than 120 seconds after its first, before one analysis runs. That turned 568 messages into 154 analyses in the demo day.
2. **Skip small talk.** A burst of only "hi" and "thanks" closes with no analysis.
3. **Analyse.** The analyzer returns issues with a category, an urgency and the exact message that supports it. The demo uses a keyword analyzer. A model such as Claude plugs in behind the same interface: `build_prompt` and `parse_reply` show the contract.
4. **Validate the model's answer in code.** An issue is kept only if its category is known and its evidence quotes a real message, so an invented complaint never becomes a ticket.
5. **One ticket per problem.** The same problem raised again in a conversation doesn't open a second ticket.

## Run it

```
python3 -m triage                               # replays the made-up day
python3 -m unittest discover -s tests -t .      # 6 tests
python3 charts.py                               # redraws docs/triage-day.png (needs matplotlib)
```
