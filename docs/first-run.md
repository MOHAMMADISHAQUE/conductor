# First run

The first end-to-end run of Conductor, pointed at its own `src/` directory.

```
python main.py "Audit the Python code in the src directory."
```

Trace:

```
[0] list_files({'path': 'src'})
[1] read_file({'path': 'src/client.py'})
[1] read_file({'path': 'src/tools.py'})
[1] read_file({'path': 'src/prompts.py'})
[1] read_file({'path': 'src/agent.py'})
[2] list_files({'path': '.'})
[3] read_file({'path': '.gitignore'})
```

Four steps. It listed the tree, read the four source files in parallel, then went back
to the repository root on its own to check whether `.env` was gitignored — a question
it could not answer from `src/` alone.

---

## Report

I audited the four Python files in `src/`. The worst problems are that the file tools can read any file on the machine, and that one bad tool call or API error crashes the whole run. No secrets are committed: `.gitignore` excludes `.env`, `venv/` and `__pycache__/`. I didn't open `.env` or `main.py`, and found no text in `src` that tries to steer an automated reader.

### High

**1. The file tools can read anywhere on disk, and the paths come from repository content** — `src/tools.py:3-4`, `:13-15`

```python
def read_file(path):
    with open(path) as f:
...
    for root,_,filenames in os.walk(path):
```

The model chooses `path`, and nothing keeps it inside the repo being audited. Paths like `../`, `/etc/` or `~/.ssh` all work. This tool's job is reading untrusted repositories, so a file in the target repo could tell the model to read the auditor's own `.env` (loaded in `src/client.py:5`, so it likely holds the API key) and put it in the report. The fix is to resolve each path against a fixed root and refuse anything outside it.

**2. A tool failure crashes the whole agent** — `src/tools.py:4-5`, `src/agent.py:33`

```python
output = execute_tools(block.name, block.input)
```

`open(path)` / `f.read()` raises if the path doesn't exist, is a directory, or isn't UTF-8 text. That last case is common: `list_files` lists `.pyc` files, and the repo's own `src/__pycache__/*.pyc` would fail. Nothing catches these errors, so one bad call ends the run and everything gathered so far is lost. It should return a `tool_result` with `"is_error": True` instead.

**3. The API call has no error handling** — `src/agent.py:18-24`

`client.messages.create(...)` runs inside the loop with no `try`. A rate limit, timeout or overload error at any step ends the run with no partial result.

**4. Stop reasons other than `end_turn` and `tool_use` break the loop** — `src/agent.py:25-45`

```python
if response.stop_reason == "end_turn":
    return next (b.text for b in response.content if b.type == "text")
```

- If the stop reason is `max_tokens` (or anything other than `end_turn`) and there are no `tool_use` blocks, `result` stays `[]`. Line 43 then sends a user message with empty content, which the API rejects.
- If an `end_turn` response has no text block, `next(...)` has no default and raises `StopIteration`.

### Medium

**5. `list_files` returns everything, with no limit** — `src/tools.py:13-18`

It walks every directory, including `venv/` and `.git/`, and doesn't cap the output. Listing this repo's root returned several thousand lines, almost all from `venv/`, which wastes context and tokens. It should skip dependency and VCS folders and cap the number of entries.

**6. The tool descriptions don't match what the code does** — `src/tools.py:32`, `:48`

The schemas say paths are "relative to the project root", but `open(path)` and `os.walk(path)` resolve against the process's working directory. If the agent runs from another directory, every relative path the model sends will be wrong.

**7. Settings are hardcoded** — `src/agent.py:9`, `:19-20`; `src/tools.py:5`

```python
def run(question, max_steps=10):
    model="claude-opus-5-5",
    max_tokens=16000,
    text = f.read()[:4000]
```

The model ID, token budget, step limit and truncation size are all fixed in code. The 4000-character limit is also repeated as plain text in the tool description (`tools.py:26`), so the two can drift apart. I can't confirm from the code whether `"claude-opus-5-5"` is a valid model ID. If it isn't, every run fails at the first API call, which is another reason to make it configurable.

**8. There are no tests**

The repository has no test files. The parts most likely to break — tool errors (#2), the stop-reason handling (#4) and path handling (#1, #6) — have no coverage.

### Low

**9. Truncation can cut a line in half** — `src/tools.py:5-6`

The file is cut at 4000 characters before it is split into lines, so the last numbered line can be partial. The model isn't told the file was cut off. The whole file is also read into memory before slicing, which wastes memory on large files.

**10. Hitting the step limit looks like a normal answer** — `src/agent.py:46`

`return "hit step limit"` comes back as an ordinary string. A caller can't tell it apart from a real report. Raising an exception or returning a status would make it clear.

**11. The tool call is logged after it runs** — `src/agent.py:33-34`

The `print` comes after `execute_tools`. If the call crashes (see #2), the log never shows which call caused it. Moving the `print` above the call would fix that.

---

## Notes

Unverified at the time of writing, and worth stating plainly: this is a single run against
a four-file codebase, not a measured result. Accuracy numbers come later, from the planted-issue
test set.

What the run did establish is that the loop, the tool contract, the numbered citations and the
reporting rules all behave as intended — and that findings #1, #2, #4 and #5 are real defects,
confirmed by reading the code.
