# Skynet 0.0

**A workflow for building complex projects and apps with several LLMs. A strong model leads, cheaper models do most of the typing, and programs decide what passes.**

Václav Němec, Founder of Ambrosigen

## The goal

One LLM in one long chat can build a small app. In a complex project this stops working. The model forgets what was decided last week, the most expensive model spends its quota on typing, and nobody can say whether the code is correct, because the only one who checked it is the model that wrote it.

Skynet 0.0 is a general workflow for any such project. It lets LLMs from different providers work together, gives each of them the job it is good at, and keeps the project consistent over hundreds of sessions. The workflow itself is also never finished. Its rules, models and tools are changed whenever real work shows a better way.

The aim is efficiency, which means four things at once:

- **Quality.** The result is checked by tests, by programs and by other models, not by the word of its author.
- **Cost.** Cheaper and free models are used wherever their work can be checked.
- **Fit.** Each task goes to the suitable model, which is not always the cheapest one.
- **Continuity.** A short set of documents keeps every important decision and lesson, so that any new session can carry on.

The workflow is not tied to one provider. What stays is the roles (lead, worker, reviewer), while the models behind them change whenever a better or cheaper one comes. In the current setup Claude leads, and GPT, Gemini, Qwen and others write, review or read.

It is also meant for people who do not read code. The owner of the project decides what should be built and judges the result. The rest is on the models and the programs.

**What you get here.** The method, the review agents, the proxy configuration with key rotation, and one worked example that you can run by hand. The scripts that automate the whole loop are not published yet.

## How a task runs

1. **Plan and test.** The lead model plans the task. Wherever a test is possible, it also writes the test that will judge the result, before any code exists. Some things cannot be tested (how a screen looks, for example), and there the owner's eye decides at the end.
2. **Go.** A plan-reviewer looks for wrong assumptions, open questions and wrong results that would still pass the test. Then the owner reads the plan and says go.
3. **Cards.** The plan is cut into small work orders called *cards*. One card is one change of up to 150 lines of code, with its own test where there is one.
4. **Delegation.** A worker model writes the code in its own copy of the project. It may read the test, but not change it. The cheapest suitable worker starts, and if it fails, the next one gets the card together with the error of the last attempt.
5. **A program decides.** All tests and the code checker (linter) have to pass. No model has a vote here, and a worker saying "done" means nothing.
6. **The code is broken on purpose.** A program corrupts the new code and runs the tests again. If they stay green, the tests are too weak, and the card is on hold until a better test exists or somebody writes down why it does not matter.
7. **Review.** When all cards of the task have passed, the lead reads the whole change once. Three reviews follow. An outside view makes claims about what is wrong, the breaker tries to prove them, and the spec-checker compares the result with what the owner asked for.
8. **Commit and record.** The change is committed, its facts go to the project documents, and the next task starts in a new session.

Why step 6? In a trial, one worker got a task that could not be solved. It returned a number that claims to be equal to everything, and all tests passed.

## The agents

The rule behind the table is simple. Where a program can check the result, the cheapest model that passes is good enough. Where nothing can check it (a plan, a design, a review), use a strong model, because a mistake there passes silently.

| Agent | What it does | Model now (December 2026) |
|---|---|---|
| Lead | plans, writes cards and tests, reads and accepts the change | Claude Opus 5.6 |
| Workers | write the code, in this order until one passes | Qwen4 35B-A3B on the local computer (small cards), Nemotron 3.5 Super, or Gemini 3.8 Flash when it is out of quota or fails (both on free keys), Claude Haiku 5.5, GPT-6.2 Sol |
| [Plan-reviewer](agents/plan-reviewer.md) | checks the facts a plan stands on, and asks which wrong result would still pass its tests | Claude Opus, for important changes Claude Fable 5.2 |
| Outside view | a model from another provider reads the finished change and makes claims about what is wrong (for important changes a second Claude model does the same beside it) | GPT-6.2 Sol, for important changes GPT-6.3 Astra and Claude Fable 5.2 |
| [Breaker](agents/breaker.md) | tries to make the change fail, and proves or drops each claim of the outside view | Claude Opus |
| [Spec-checker](agents/spec-checker.md) | compares the change with the owner's own words, and reports what is missing and what nobody asked for | Claude Sonnet, for important changes Claude Opus |

No reviewer sees the conversation in which the change was made. The blind spots of the author are exactly what they should not inherit.

## Main features

### Sense first

Rules written for an LLM have one weakness. A good model follows them even when they make no sense in the given case. Therefore one rule stands above the others:

> Every rule serves one aim: good work for the least of the owner's time and of the model quota. Where a rule clearly defeats it, or a clearly better way exists, take that way and say so.

Each exception is written down in one line (which rule, why, what was done instead). The exceptions are read together from time to time, and a rule that is often set aside gets rewritten or deleted. Some things are never up to the model, namely publishing and other steps that are hard to undo, the checks before a commit, its own permissions, and the decisions of the owner.

### Session management

A long session is expensive, because the model reads everything again on every turn, and once the context is compressed, it works from a summary that can be wrong.

- **One task, one session.** A new topic goes to the backlog, not into the running chat.
- **A start routine** reads where the project stands, compares it with Git and says what is next, in three points.
- **Every answer ends in a clear state:** *Needs you* (numbered questions with options and a suggestion), *Working* (cards are running and report back), or *Done* (what, the evidence, and what comes next).
- **A hand-over file** carries unfinished work to a new session. It holds the task, the owner's decisions in their own words, what is verified, what is open, the next step and known traps. A cheap model then reads only this file and says what it could not understand from it.
- **A reminder** goes to the model when its context passes 150,000 tokens, and again at 250,000, to offer a new session once the current task is done.
- **A closing program** refuses to call a session closed while its work is not committed, a question to the owner is not written down, or a document has grown over its size limit.

### Unattended runs

After the owner says go, nobody has to watch. The cards of a task run one after another, each one on top of the one before. The run stops when a card fails or is on hold, and the lead is woken once, with all verdicts and the whole change. Each worker has a time limit. When the lead's own quota is spent, prepared cards can still run on another model, and their results wait for acceptance.

### Project memory

| File | What it holds |
|---|---|
| `CLAUDE.md` | standing rules, the map of the documents, the test command (other tools use `AGENTS.md`) |
| `STATE.md` | where the project stands, at most five next tasks with reasons, decisions waiting for the owner |
| `BACKLOG.md` | agreed work, one item each, deleted when done |
| `DECISIONS.md` | why things are the way they are |

Each fact has one home, because a second copy will sooner or later say something else. The files have size limits, status is rewritten and never appended, and history stays in Git. Lessons that are useful in every project go to a shared memory outside of it. A setup routine creates this set of documents for a new project, and a repair routine cleans it up when it has grown too big or contradicts itself.

### One address for all API models, with key rotation

All API models sit behind one local proxy ([LiteLLM](https://docs.litellm.ai)). A task asks for a role, for example `worker-free`, never for a model or a key. Behind the role there are several slots in a fixed order. When one runs out of quota, it is rested for a while and the next slot answers. When a provider fails, the request also goes on to the next slot, so the worker carries on in the middle of its card. [The example configuration](proxy/litellm_config.yaml) has one OpenRouter and one Gemini slot.

Paid models have roles of their own and are not part of this rotation. It reacts to an error of the provider, not to bad code, so a paid slot could only spend money without anybody asking for it. A paid worker gets a card only when the cheaper ones have failed.

### Local models

Small cards and bulk reading go first to a model on your own computer, which costs nothing and sends nothing out. Only one local job runs at a time, and when the model is busy, the card goes on to the next worker.

### Rules that programs enforce

A written rule informs, but it does not stop anybody. Rules that matter are therefore small programs (hooks) that refuse the action or report the mistake at once. For example, the lead cannot write more than 30 lines of product code by hand before it has to delegate (unless the owner allows it), it cannot load a whole large source file into its context, and Python code goes through the linter right after each edit. When the same mistake comes back, the lesson should become a program, not one more sentence in the rules.

### Data mining

The same idea works for reading large sets of documents. Two cheap models read each text independently, a program checks their quotes against the source, and a stronger model gets only the cases where the two disagree. The quality is measured on a sample that a stronger model has read and ruled on, before anybody trusts the rest.

### A record of every run

Each attempt of a worker is logged with its model, verdict, time and cost. A report shows how often each model passes on each kind of task, and what was spent this month. The reviewers are counted too, by how many of their claims proved to be true.

## The setup it runs on

| Part | Used now |
|---|---|
| Computer | Lenovo ThinkPad P16v Gen 2, Intel Core Ultra 9 185H, 48 GB RAM, NVIDIA RTX 3000 Ada with 8 GB, 2 TB SSD, Windows 11 Pro |
| Harness | Claude Code, for the lead and also for most workers that are not Claude |
| Subscriptions | Claude Max, ChatGPT Plus (GPT through the Codex command line) |
| API | OpenRouter with a budget of $40 a month for paid models, free tiers of OpenRouter and Gemini |
| Local model | Qwen4 35B-A3B (4-bit) on [PolyStrata](https://github.com/simplexai-labs/PolyStrata) with 64k context. It is bigger than the memory of the graphics card, so the 48 GB of RAM matter |

You do not need all of this. Claude Code, LiteLLM and two free keys are enough for steps 1 to 6 of the example below, the review in step 7 also needs access to Claude. The agents and commands here are written for Claude Code. With another harness the method stays the same, but you have to translate them, and this has not been tried yet.

## What you should know first

- **Your code leaves your computer.** It goes to the provider of every model you use, except the local one.
- **Free models may train on what you send.** Do not use them for a client's code or anything confidential.
- **The worker is not locked in.** The command below keeps its file tools in one folder, but the code it writes runs with your rights when the tests run. Use a computer or an account with nothing private on it.
- **Free limits belong to an account, not to a key.** Read the provider's rules before you use more than one account.

## Try it: one card by hand

You need Git (with your name and e-mail set), Python with `pytest` and `ruff`, [Claude Code](https://claude.com/claude-code), LiteLLM (`pip install "litellm[proxy]==1.106.6"`), and a free key from OpenRouter and from Google AI Studio. The commands are for a Bash shell (on Windows, Git Bash). If your system knows only `python3`, write that instead of `python`, also in `example/card.md`.

**1. Copy the reviewers** to where Claude Code looks for them. If you already have agents with these names, save them first, because the command overwrites them.

```bash
mkdir -p ~/.claude/agents && cp agents/*.md ~/.claude/agents/
```

**2. Start the proxy.** Its [configuration](proxy/litellm_config.yaml) has one OpenRouter and one Gemini slot. When the first is out of quota, the second one answers.

```bash
export OPENROUTER_API_KEY=...  GEMINI_API_KEY=...
export LITELLM_MASTER_KEY=sk-$(openssl rand -hex 24)
export PYTHONUTF8=1    # on Windows the proxy does not start without it
litellm --config proxy/litellm_config.yaml --host 127.0.0.1 --port 4000 &
```

It needs up to a minute to start. Keep `--host 127.0.0.1`, because without it everybody on your network can spend your keys.

**3. Make a copy for the worker.** The folder [`example/`](example/) holds a real card, its test, and the code before the change.

```bash
mkdir ../skynet-base && cp -r example/. ../skynet-base && cd ../skynet-base &&
git init -q && git add . && git commit -qm "base: the test is here, the function is not" &&
git clone -q . ../skynet-run && cd ../skynet-run &&
python -m pytest -q test_window.py    # red, "cannot import name 'sliding'"
```

If it is red for any other reason, repair that first. For a second try, go back to the Skynet folder and delete `../skynet-base` and `../skynet-run`.

**4. Send the card.** The first line keeps your two provider keys away from the worker, which gets only the key of the local proxy (any other secret you export stays visible).

```bash
env -u OPENROUTER_API_KEY -u GEMINI_API_KEY -u LITELLM_MASTER_KEY \
ANTHROPIC_BASE_URL=http://127.0.0.1:4000 ANTHROPIC_API_KEY=$LITELLM_MASTER_KEY \
ANTHROPIC_DEFAULT_HAIKU_MODEL=worker-free \
claude -p --bare --model worker-free --permission-mode acceptEdits \
  --allowedTools "Bash(python -m pytest:*)" \
  -- "$(cat card.md)"
```

**5. Check it.** Only `pipeline.py` may have changed. Put the test back as it was, then run tests and linter.

```bash
git status --short
git checkout -q HEAD -- test_window.py
python -m pytest -q test_window.py && ruff check --isolated --select E9,F pipeline.py
```

**6. Break it.** Write `return []` as the first line of the new function and run the last command again. It has to be red. Undo that edit by hand and read the change (`git diff`) before you take it over. You can compare it with [what another model wrote for the same card](example-result.md).

**7. Have it reviewed.** Open Claude Code in `skynet-run` and ask, for example, "Use the breaker agent on the uncommitted change in this folder and make it fail." The spec-checker also needs your own words, so tell it what you asked for.

**If the card fails,** copy the error to the end of `example/card.md`, start again from step 3 and send it to a stronger model. Every model gets a name of its own in the proxy configuration, and you write that name instead of `worker-free` (twice in step 4). A local model works in the same way:

```yaml
  - model_name: worker-local
    litellm_params:
      model: openai/NAME-YOUR-LOCAL-SERVER-SHOWS
      api_base: http://127.0.0.1:8080/v1
      api_key: none
```

## How to write a good card

- One card, one change, one test.
- Give the name of the function, what goes in and what comes out.
- Say which files may change.
- Keep it under 150 lines of new code.
- If every model fails, look for the mistake in the card first.

## Files

| File | What it is |
|---|---|
| `agents/` | plan-reviewer, breaker and spec-checker, for Claude Code |
| `example/`, `example-result.md` | one real card, and what came out of it |
| `proxy/litellm_config.yaml` | proxy configuration, key rotation with two slots |
| `LICENSE` | MIT |
