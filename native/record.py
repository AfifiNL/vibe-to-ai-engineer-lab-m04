"""Record one real tool call through the Anthropic API, so the lab can show it without a key:   python3 native/record.py

Needs the official package (pip install anthropic) and an API key in the environment variable ANTHROPIC_API_KEY.
Never put the key in this folder. The run is billed to that key (two requests of the small model).

The same question as module 4's lookup demo ("Where is my order LL20425? It hasn't arrived yet."), the same shop
sections, and the brief of the saved step lookup with one change: the hand-made ticket form is gone, and lookup_order
travels as a real tool (native/support-native.md). The model asks for the tool; this code runs tools.lookup_order and
sends the result back; the model then writes the answer. Both requests and both replies are saved as they came in
native/where-order.json; native/show.py prints them, with no key.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import assistant  # noqa: E402
import model  # noqa: E402
import tools  # noqa: E402

QUESTION = "Where is my order LL20425? It hasn't arrived yet."
OUT = HERE / "where-order.json"
SYSTEM = (HERE / "support-native.md").read_text().split("---\n", 1)[1]
TOOL = {
    "name": "lookup_order",
    "description": ("Look up one Larkfield Lamps order by its order number. Returns the order's status, item, the date "
                    "it was placed and its tracking number, or found: false when no such order exists. It never returns "
                    "the customer's name or email. Use it whenever the customer names an order and asks about it."),
    "input_schema": {"type": "object",
                     "properties": {"order_id": {"type": "string", "description": "The order number, for example LL20425"}},
                     "required": ["order_id"], "additionalProperties": False},
    "strict": True,
}


def main():
    import anthropic                                        # pip install anthropic
    client = anthropic.Anthropic()                          # reads ANTHROPIC_API_KEY from the environment
    _, messages = assistant.build_prompt(QUESTION)          # the shop sections, picked from recordings (replay)
    base = {"model": model.SETTINGS["model"], "max_tokens": model.SETTINGS["max_tokens"], "system": SYSTEM, "tools": [TOOL]}
    steps = []
    first = client.messages.create(**base, messages=messages)
    steps.append({"request": {**base, "messages": messages}, "reply": first.model_dump(mode="json")})
    calls = [b for b in first.content if b.type == "tool_use"]
    if first.stop_reason == "tool_use" and calls:
        results = []
        for call in calls:                                  # this code decides and acts; the model only asked
            out = tools.TOOLS[call.name](**call.input) if call.name in tools.TOOLS else {"error": f"tool {call.name!r} is not allowed"}
            results.append({"type": "tool_result", "tool_use_id": call.id, "content": json.dumps(out)})
        messages2 = messages + [{"role": "assistant", "content": first.content}, {"role": "user", "content": results}]
        second = client.messages.create(**base, messages=messages2)
        dumped = messages + [{"role": "assistant", "content": [b.model_dump(mode="json") for b in first.content]},
                             {"role": "user", "content": results}]
        steps.append({"request": {**base, "messages": dumped}, "reply": second.model_dump(mode="json")})
    OUT.write_text(json.dumps({"recorded": time.strftime("%Y-%m-%d %H:%M"), "sdk": anthropic.__version__,
                               "question": QUESTION, "steps": steps}, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(steps)} requests saved to {OUT.relative_to(HERE.parent)}; first stop_reason {first.stop_reason}")


if __name__ == "__main__":
    main()
