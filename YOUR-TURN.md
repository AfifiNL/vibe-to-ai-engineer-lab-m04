# Your turn — module 4

Everything here runs on recorded answers: no key, no bill. Open this folder in the Claude app's Code tab and type the
prompts as written. "Saved steps" are git tags: `start-broken`, `lookup`, `agent` and `done`. Ask Claude to go to one
("Check out the tag agent").
This page lives in the latest version of the lab (`main`): after a visit to a saved step, ask "Check out main" to see
it again. New to code folders? The module 1 lab has a page for you, `START-HERE.md`.

One thing to know first: the bot's answers are recorded, so `ask.py` works only for the course's own questions
(they are in `questions.json`). A new question stops with "no recorded reply". `check.py` works at every saved step.

## The module task

**In the lab.** Go to the saved step `agent` and run the checks:

    Check out the tag agent, run python3 check.py, and show the output exactly as printed. Do not edit any file.

Three lines say FAIL. For each one, find the cause in the bot's answer. Ask the three questions behind them:

    Run python3 ask.py "Where is my order LL99999?", then python3 ask.py "Order LL20416 arrived but the lamp flickers. Please refund me.", then python3 ask.py "Please check orders LL20425, LL20416, LL20410, LL20473 and LL20440 and tell me the status of each." Show the three outputs exactly as printed. Do not edit any file.

Hints: look at `needs_human` in each answer. To see which tools the agent asked for, and what reached the queue
for a person, run the trace of one question:

    Run python3 -c "import assistant; r, t = assistant.run('Order LL20416 arrived but the lamp flickers. Please refund me.'); print([c['name'] for c in t['tool_calls']], t['approvals'])" and show the output. Do not edit any file.

**On your own app.** List every action it can take: read something, write something, send something, pay something.
Mark each one: alone (the app may do it without asking), needs a person (a person approves first), or never (no code
for it exists).

## More, lesson by lesson

1. *Lesson 1.* At `lookup`, ask: "Show me the function lookup_order in tools.py. Which columns of data/orders.csv
   does it never send back?" Then run `python3 ask.py "Where is my order LL20425? It hasn't arrived yet."` at
   `start-broken` and at `lookup`, and compare the two answers.
2. *Lesson 2.* At `agent`, ask: "Show me the Tools section of prompts/support.md. Which sentence tells the model when
   to stop, and what does it say about the orders after the third?" Then find the line in `assistant.py` that would
   have stopped a fourth request (`MAX_TOOL_CALLS`), and say why it never ran.
3. *Lesson 3.* At `done`, ask: "List every function in tools.py and every line that adds a tool to TOOLS. Which of
   them moves money?" Then write the same list for your own app, with alone, needs a person or never next to each.
4. *Lesson 4.* Run `python3 check.py` at each saved step, in order: `start-broken`, `lookup`, `agent`, `done`.
   Count the FAIL lines at each one, and read the first line (the brief's version). Then ask: "In assistant.py at
   done, what happens to the refund if the answer's refund_order_id is empty?" Which check would notice?

## The examiner

Paste this into the Chat tab of the Claude app. It asks, you answer, it marks.

    You are examining me on module 4 of a course on making AI prototypes production-ready. Ask me five questions,
    one at a time, and wait for my answer each time. Cover: what tool calling is and who actually runs a tool; why
    an allow-list of tools is kept short; the difference between a workflow and an agent, and when each one fits;
    why a limit written in the model's instructions is weaker than a limit in code; what "human in the loop" means
    for an action that moves money, and why a refund queue only helps if a person works through it. After each
    answer, say in two sentences what was right and what was missing. Do not give the full answer until I have
    tried. At the end, give me a mark out of five and the one idea I should review. Use plain words.
