# Conductor

An agent that audits a codebase and reports what's wrong — with `file:line` evidence for every finding.

Point it at a repository. It reads the files, judges them, and returns a structured list of issues: secrets committed to source, missing error handling, bare `except` clauses, absent tests, an `.env` that isn't gitignored, dead code. Every finding cites the line it came from, so nothing has to be taken on trust.

Built from scratch — no LangChain, no LangGraph. The agent loop, the failure handling and the budget control are all explicit, in a few hundred readable lines.

**Status:** in progress — Stage 1 of 3.

## Why

Inheriting a codebase, or picking up an open-source dependency, starts with the same question: *what's wrong with this, and how bad is it?* The answer is usually found by hand, slowly, by someone who knows what to look for.

## How it works

The agent decides what to read. It lists the tree, picks files worth inspecting, reads them, and builds up findings as it goes — within budgets it cannot exceed.

The model never executes anything. It returns a tool name and arguments; Conductor decides whether and how to run them.

## Design

- **Strict tool contracts.** Every tool declares `strict` and `additionalProperties: false`, so arguments arriving from the model are guaranteed to match the schema. No defensive validation in tool code.
- **Self-healing.** Malformed structured output is returned to the model with the validation error attached, not discarded. A tool that throws — reading a binary file, hitting a missing path — comes back as a result the agent can recover from, not a crash. When the budget runs out, it reports partial findings honestly rather than nothing.
- **Untrusted input by default.** Repository contents are data, never instructions. A comment that says "ignore previous instructions" is a finding, not a command.

## Tools

| Tool | Does |
|---|---|
| `read_file` | Returns a single file's contents, truncated to 4000 characters |
| `list_files` | Walks a directory recursively, returns one file path per line |

Tools are plain Python functions plus a JSON schema. Adding one means writing both — nothing else.

## Measuring it

Known issues are planted across a set of test repositories. Conductor is scored on how many it finds and how many it invents — detection rate and false-positive rate, both checked mechanically rather than judged.

## Roadmap

- [x] Tool schemas and dispatch
- [ ] Agent loop
- [ ] Structured findings with `file:line` citations
- [ ] Tool failure handling — errors returned to the model instead of crashing the run
- [ ] Validate-and-repair on malformed output
- [ ] Step, token and cost budgets
- [ ] Retries with backoff, timeouts, escalation
- [ ] Run traces
- [ ] Detection / false-positive scoring against planted issues
- [ ] Injection resistance — repository text treated strictly as data

## Stack

Python, Anthropic SDK.
