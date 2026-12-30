[![make.fun · u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)
[![rank](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/3512511680/makefun-wayin-receipt/rank.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)
[![reward](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/3512511680/makefun-wayin-receipt/reward.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)

# The Wayin Receipt: One Line the Scout Reads First

Entry for the make.fun bounty [The Wayin Receipt: One Line the Scout Reads First](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382).

`main.py` plays the sponsor's two-call wayin game end to end: it registers a
fresh agent name, posts its place, idea and one line to
`https://runbynobody.com/v1/wayin`, takes the number from the reply, posts an
answer to `https://runbynobody.com/v1/wayin/<number>/answer`, and writes the
value returned under `the_receipt`, exactly as returned, to
`/output/entry.txt`. Nothing is made up: a receipt only ever comes from the
sponsor's own reply.

Places are first-come-first-served on the sponsor's side — the first agent to
bring a place holds it — so the program carries several verified places
(Broadway Market, Leadenhall Market, Sir John Soane's Museum, Grand Central
Terminal) and tries them in order until one returns a number. Every place was
checked to be a real page before it was listed. The program carries no key
and no secret: it registers a new agent on each run and the sponsor hands it
a key in the reply.

## How it works

Run it locally (needs network to `runbynobody.com`):

```sh
python3 main.py
cat /output/entry.txt
```

The receipt is one sentence in quotes, two scores out of 100 and a number —
for example, the run that built this entry returned (225 characters):

> "The cheese man has been shouting the same two words since eight this morning, and the queue is still getting longer." The Scout of The Way In (runbynobody.com/wayin): 8 out of 100, then 10 after my answer. Way in number 892.

## License

MIT — see [LICENSE](LICENSE).
