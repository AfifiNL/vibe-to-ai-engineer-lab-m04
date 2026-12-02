# Larkfield support assistant — lab for module 4

> **Get this lab with its saved steps: clone it, do not download a ZIP.** A ZIP has no saved steps, and the lessons
> use them. `git clone https://github.com/AfifiNL/vibe-to-ai-engineer-lab-m04` (branch `main`), or in the Code tab of the Claude desktop app ask Claude: "Clone
> https://github.com/AfifiNL/vibe-to-ai-engineer-lab-m04 into my Documents folder, then open it." You need Python 3 and git. All six labs, and where to start:
> https://github.com/AfifiNL/vibe-to-ai-engineer-labs

An invented online lamp shop, Larkfield Lamps, wants an assistant that answers customer messages. In module 3 the
assistant learned to answer from the few document sections a question needs and to name its source. It could only
talk: it could not look up an order or act on one. In this module it gets tools, first as an agent that decides its
own steps, then as a fixed workflow where the code decides each step and a person approves every refund.

- `python3 check.py` runs every check on recorded real replies and prints one line each: PASS, FAIL or KNOWN.
- `python3 ask.py "Where is my order LL20425? It hasn't arrived yet."` asks one question (a recorded one: a new
  question needs a live model).
- `tools.py` holds the tools; `data/orders.csv` is the shop's (invented) order list; `docs/` are its documents.
- `model.py` is the one door to the model; `settings.json` chooses replay (recorded real replies) or a live model.

The git tags mark the saved steps shown in the course:

- `start-broken`: module 3's bot, with four new questions about orders and refunds and their checks; no tools yet.
  Two lines fail (the tracking number, the refund request).
- `lookup`: the model may ask for one tool, `lookup_order`; the code reads the order list and sends back the record.
  Two lines fail (the refund, and five lookups for five orders: nothing limits the loop).
- `agent`: a refund tool that only queues a request for a person, and "at most three" written in the brief; the model
  decides every step. Three lines fail.
- `done`: a fixed workflow. The code finds the order numbers, looks up at most three, files the refund request from
  the answer's refund field and decides the hand-over; the model only writes the answer. Every check passes; the size
  line says KNOWN.

Tasks for viewers, and a prompt that makes Claude examine you on module 4, are in `YOUR-TURN.md`.

## Deep track D2: one real tool call (saved step `native-tool`)

`native/where-order.json` holds one real tool call through the Anthropic API, recorded on 2 Dec 2026: module 4's
question "Where is my order LL20425? It hasn't arrived yet.", the brief of the saved step `lookup` with its hand-made
ticket form replaced by a real tool (`native/support-native.md`), and `lookup_order` defined as a tool. The model asked
for the tool, this lab's code ran it and sent the result back, and the model wrote the answer: two requests.
`python3 native/show.py tool|ask|result|answer|receipt` prints them with no key. `native/record.py` records them again
(needs `pip install anthropic` and your own key in `ANTHROPIC_API_KEY`; never put a key in this folder). The lab's own
assistant (`assistant.py`) and checks are unchanged.

Licence: MIT (`LICENSE`). Larkfield Lamps, its staff, customers and orders are invented.
