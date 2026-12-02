"""Show one real tool call, saved by native/record.py. No key and no model call:

    python3 native/show.py tool       the tool as the model receives it: name, description, the shape of its input
    python3 native/show.py ask        the first reply: its blocks, the tool request, why it stopped
    python3 native/show.py result     what this lab's code sent back: the tool result
    python3 native/show.py answer     the second reply: the answer, why it stopped
    python3 native/show.py receipt    the token counts of both requests, by the service's own count
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
DATA = json.loads((HERE / "where-order.json").read_text())
STEPS = DATA["steps"]


def blocks(reply):
    for i, b in enumerate(reply["content"], 1):
        if b["type"] == "thinking":
            print(f"  block {i}: thinking (empty: by default this model does not return its thinking text)"
                  if not (b.get("thinking") or "").strip() else f"  block {i}: thinking")
        elif b["type"] == "text":
            print(f"  block {i}: text")
            for line in b["text"].splitlines():
                print(f"    {line}")
        elif b["type"] == "tool_use":
            print(f"  block {i}: tool_use")
            print(f"    name:  {b['name']}")
            print(f"    input: {json.dumps(b['input'])}")
        else:
            print(f"  block {i}: {b['type']}")
    print(f"stop_reason: {reply['stop_reason']}")


def show_tool():
    t = STEPS[0]["request"]["tools"][0]
    print(f"name:        {t['name']}")
    print("description:")
    words, line = t["description"].split(), ""
    for w in words:
        if len(line) + len(w) > 90:
            print(f"  {line.strip()}")
            line = ""
        line += w + " "
    print(f"  {line.strip()}")
    print(f"input shape: {json.dumps(t['input_schema'])}")
    print(f"strict:      {t.get('strict', False)}")


def show_ask():
    print(f"Question: {DATA['question']}")
    print("First reply:")
    blocks(STEPS[0]["reply"])


def show_result():
    msg = STEPS[1]["request"]["messages"][-1]
    for r in msg["content"]:
        print(f"role: {msg['role']}")
        print(f"  type: {r['type']}")
        print(f"  tool_use_id: {r['tool_use_id']}")
        print(f"  content: {r['content']}")


def show_answer():
    print("Second reply:")
    blocks(STEPS[1]["reply"])


def show_receipt():
    print(f"Recorded {DATA['recorded']} with the anthropic package {DATA['sdk']}, model {STEPS[0]['request']['model']}.\n")
    print(f"{'REQUEST':10} {'INPUT':>8} {'OUTPUT':>8} {'OF IT THINKING':>15} {'STOPPED':>10}")
    tin = tout = 0
    for n, s in enumerate(STEPS, 1):
        u = s["reply"]["usage"]
        th = (u.get("output_tokens_details") or {}).get("thinking_tokens")
        tin += u["input_tokens"]
        tout += u["output_tokens"]
        print(f"{n:<10} {u['input_tokens']:>8,} {u['output_tokens']:>8,} {th if th is not None else '-':>15} {s['reply']['stop_reason']:>10}")
    print(f"{'both':10} {tin:>8,} {tout:>8,}")
    print("\nCounted by the model's service (the usage of each reply). One question, two requests.")


if __name__ == "__main__":
    what = sys.argv[1:] or ["tool", "ask", "result", "answer", "receipt"]
    for i, w in enumerate(what):
        if i:
            print()
        {"tool": show_tool, "ask": show_ask, "result": show_result, "answer": show_answer, "receipt": show_receipt}[w]()
