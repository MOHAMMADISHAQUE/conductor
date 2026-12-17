# Conductor

A minimal agent harness for Claude — tool calling, failure handling and budget control, with no framework underneath.

Agent frameworks bundle the loop, the retries, the context handling and the tracing into one opaque dependency. Conductor keeps that layer small, explicit and readable: a few hundred lines you can open, follow and change.

## What it does

Give it a question and a set of tools. It decides which tools to call, runs them, feeds the results back, and keeps going until it has an answer — within limits you set.

## Tools

| Tool | Does |
|---|---|
| `read_file` | Returns a single file's contents, truncated to 4000 characters |
| `list_files` | Walks a directory recursively, returns one file path per line |

Tools are plain Python functions plus a JSON schema. Adding one means writing both — nothing else.

## Design

- **Strict tool contracts.** Every tool declares `strict` and `additionalProperties: false`, so arguments arriving from the model are guaranteed to match the schema. No defensive validation in tool code.
- **Explicit dispatch.** The model never executes anything. It returns a tool name and arguments; Conductor decides whether and how to run them.


## Roadmap

- [x] Tool schemas and dispatch
- [ ] Agent loop
- [ ] Tool failure handling — errors returned to the model instead of crashing the run
- [ ] Step, token and cost budgets
- [ ] Retries with backoff, timeouts, escalation
- [ ] Run traces
