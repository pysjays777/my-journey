[← Back to portfolio](../README.md)

# Promotion assistant (Tagster): concept demo

![Tool calls the model asked for, and which ones code let run](docs/tool-calls.png)

A chat assistant for promotion questions: *is this shop in a promotion, who owns it, what's the price, can you remind the owner?* At work I built and run the real one, now in beta, and it cut a multi-step lookup from 1 to 2 hours to about 5 minutes. This is a clean-room version: new code, made-up shops, people and prices.

## The idea

```mermaid
flowchart LR
    U["Message from<br/>a signed-in user"] --> M["Model<br/>proposes tool calls"]
    M --> E{"Executor<br/>(code)"}
    E -- allowed --> T["Tools<br/>lookup, owner, access check,<br/>reminder outbox"]
    E -- stopped --> R["Plain refusal"]
    T --> F{"Reply check<br/>(code)"}
    R --> F
    F --> U
```

A prompt can ask a model to behave. Only code can make sure it does. So the model only *proposes* tool calls, and the executor decides what runs:

| Rule | Where |
|---|---|
| A price is shown only if the access check said GRANTED for this caller, in this same message | `executor.py` |
| A reminder is queued only after the caller confirms, and only to the promotion's owner | `executor.py` |
| Unknown tools (like "delete") never run | `executor.py` |
| A final check blocks any reply that carries a price without access | `executor.py` |

The chart above comes from the scripted demo: the model asked for prices four times, and code let two through.

## Run it

```
python3 -m promo_assistant                      # scripted conversations
python3 -m unittest discover -s tests -t .      # 7 tests, incl. "model skips the access check"
python3 charts.py                               # redraws docs/tool-calls.png (needs matplotlib)
```

`model.py` is a keyword stand-in for the language model, so the demo needs no API key and gives the same output every run.
