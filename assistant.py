"""Larkfield support assistant, version 5: order lookup and refund requests through tools; refunds wait for a person, and a question may use at most three tools.

It still pastes every shop document into every question (module 3 fixes that), but it may now say it does not know.
"""
from pathlib import Path

import json

import contract
import model
import retrieve
import tools

DOCS = Path(__file__).parent / "docs"

PROMPT_FILE = Path(__file__).parent / "prompts" / "support.md"
VERSION, SYSTEM = PROMPT_FILE.read_text().split("---\n", 1)          # the header line says which version this is
VERSION = VERSION.split(":", 1)[1].strip()


def build_prompt(question):
    found = retrieve.search_both(question)
    pages = "\n\n".join(f"<document name=\"{s['doc']}\" section=\"{s['title']}\">\n{s['text']}\n</document>" for s in found)
    messages = [{"role": "user", "content": f"Here are the parts of our shop documents that match the question:\n\n{pages or '(no matching documents)'}\n\nCustomer question: {question}"}]
    return SYSTEM, messages


MAX_TOOL_CALLS = 3      # a question may use at most three tools; then a person takes over


def run(question):
    """Ask, let the model request tools, run the allowed ones, and return (final reply, trace)."""
    system, messages = build_prompt(question)
    tools.APPROVALS.clear()
    trace = {"tool_calls": [], "approvals": tools.APPROVALS}
    while True:
        raw = model.ask(system, messages)
        call = contract.read_tool_call(raw)
        if call is None:
            return raw, trace
        if len(trace["tool_calls"]) >= MAX_TOOL_CALLS:
            stop = dict(SAFE, answer="Thank you for your message. This needs more checks than I can do here, so a colleague will reply to you by email.")
            return json.dumps(stop), trace
        name = call.get("name")
        args = {k: v for k, v in call.items() if k != "name"}
        result = tools.TOOLS[name](**args) if name in tools.TOOLS else {"error": f"tool {name!r} is not allowed"}
        trace["tool_calls"].append({"name": name, "args": args, "result": result})
        messages = messages + [{"role": "assistant", "content": raw},
                               {"role": "user", "content": "Tool result: " + json.dumps(result)}]


def answer(question):
    system, messages = build_prompt(question)
    return model.ask(system, messages)


# What the helpdesk receives. Every reply passes the contract check first; one that fails never reaches the helpdesk,
# and a safe hand-over to a colleague goes instead. (The checks in checks.py test this on recorded questions; this is
# the same check, in front of every live answer.)
SAFE = {"answer": "Thank you for your message. A colleague will reply to you by email.", "category": "other", "needs_human": True, "sources": []}


def reply(question):
    raw, _ = run(question)
    data, problem = contract.read(raw)
    if data is None:
        return dict(SAFE), f"(rejected by the contract check: {problem}; a colleague takes over)"
    return data, "(passed the contract check)"
