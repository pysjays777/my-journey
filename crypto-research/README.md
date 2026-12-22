[← Back to portfolio](../README.md)

# Crypto research terminal: concept demo

![Signals, risk gate and paper trades on made-up candles](docs/research-terminal.png)

A side project: a research terminal where signals have to pass a risk gate before a paper trade opens, and in my full version a person makes the final call. That version pulls live exchange candles into a React dashboard. This demo keeps the core logic, runs on synthetic candles and places no orders of any kind.

## The flow

```
candles -> trend filter -> setup -> risk gate -> paper trade -> exit rules
           EMA20 > EMA100   RSI turns    1% risk cap      stop, target
                            up past 45   daily loss cap   or trend flip
                                         cooldown
```

- **Position size comes from the stop**, so every trade risks at most 1% of equity. The worst loss in the demo is about 100 on a 10,000 paper account.
- **The risk gate can say no.** Purple crosses on the chart are setups it blocked for cooldown or the daily loss limit.
- **One position at a time**, checked by the tests.

The strategy isn't tuned to look profitable. On this data it ends about flat after 22 trades. The point is that losses stay capped and every decision can be traced.

## Run it

```
python3 -m research                             # prints trades, blocks and final equity
python3 -m unittest discover -s tests -t .      # 5 tests
python3 charts.py                               # redraws docs/research-terminal.png (needs matplotlib)
```
