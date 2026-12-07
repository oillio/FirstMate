Anthropic guidance: summary for First Mate

Date: 2026-11-11. Status: reference only. These are candidate inputs, not adopted decisions.

Three documents apply:

"Building effective agents" (runtime architecture).
"Prompt engineering overview" (prompts and evals).
"Best practices for Claude Code" (how you build the project).
1. Building effective agents
Key points
Workflows vs. agents. In a workflow, code defines the path. In an agent, the LLM decides its own steps and tool use.
Start simple. Start with the simplest solution. Add complexity only when measurements show that it improves results. Often one LLM call with retrieval and examples is sufficient.
When to use each. Use workflows for well-defined tasks that need predictability. Use agents for open-ended tasks where you cannot predict the number of steps.
Frameworks. Frameworks can hide prompts and responses. This makes debugging harder. Start with the API directly. Understand a framework's internals before you use it.
Five workflow patterns:
Prompt chaining: sequential calls with programmatic checks ("gates") between steps.
Routing: classify the input, then send it to a specialized prompt, tool, or model.
Parallelization: sectioning (independent subtasks at the same time, for example a guardrail check next to the main output) or voting (the same task many times).
Orchestrator-workers: a central LLM divides a task and sends the parts to workers.
Evaluator-optimizer: one LLM makes output, a second LLM evaluates it, in a loop.
Agent controls. Use stopping conditions (for example, a maximum number of iterations). Add human checkpoints. Test in a sandbox. Errors in agents compound.
Three principles. Keep the design simple. Make planning steps visible. Design the tool interface carefully.
Tool design. Spend as much effort on tools as on prompts. Write tool descriptions for a new junior developer: examples, edge cases, limits. Design arguments that make errors difficult (poka-yoke).
Application to First Mate
Anchor watch and hazard lookout: use workflows, not agents. Put the safety logic (thresholds, alarm decisions) in deterministic code. Use the LLM only in steps that need it, for example image classification or alarm explanation. Assumption: the stack is not chosen.
Voting fits hazard lookout. Several independent detectors can vote. Make the vote rule favor the alarm. One detector must be sufficient to raise an alarm. Do not require all detectors to agree before an alarm.
Sectioning fits all subsystems. A guardrail check runs next to the main output and can block it.
Route planner is closest to an agent. The task is open-ended. It is advisory, so the risk is lower.
Do not start with an orchestrator for the full crew. Start with independent subsystems. Add coordination only when a measured need exists.
Human checkpoints map to your candidate "human review queue". Stopping conditions map to bounded loops and timeouts.
Docking assistant. The guidance does not cover real-time control. Do not put an LLM in the engine control loop.
2. Prompt engineering overview
Key points
Before you write prompts, you must have three things:
A clear definition of success criteria.
A way to test against those criteria empirically.
A first draft prompt.
Not every failure is a prompt problem. A different model can be a better fix for latency or cost.
The main technique reference is "Prompting best practices": clarity, examples, XML structure, roles, thinking, prompt chaining.
Guardrail pages: reduce hallucinations, increase output consistency, mitigate jailbreaks, reduce latency.
Application to First Mate
Write success criteria for each subsystem in the requirements doc. These criteria become the eval floors in your candidate Silent Drift design.
"Reduce hallucinations" and "Increase output consistency" apply directly to Silent Drift.
Treat external text as untrusted input: AIS text fields, chart notes, forecast text. "Mitigate jailbreaks" applies. (This is an extension of the guidance, not a direct statement in it.)
3. Best practices for Claude Code
Key points
Two types of instruction.
Non-deterministic: prompts, CLAUDE.md, skills. The model reads them and decides.
Deterministic: hooks, deny rules, managed settings. The harness enforces them every time.
Rule of thumb. If a rule must have zero exceptions, make it a hook or a deny rule. Do not rely on a CLAUDE.md line.
CLAUDE.md: keep it short. Include only information that Claude cannot find in the repo:
Test, typecheck, and lint commands.
Code that is misleading.
Decisions that are not in the repo.
Items that you corrected two times.
Stay below approximately 200 lines.
Give Claude a pass/fail check. Examples: a test, a build exit code, a script that compares output to a fixture. Ask for evidence: the command and its output.
Interview pattern. Ask Claude to interview you until it can write SPEC.md. Then start a new session to build from the spec.
Independent review. Use a reviewer that did not see the code being written: a read-only subagent, /code-review, or a second session. Tell it to skip style.
Steering. Press Esc to stop. Use /rewind to go back. After two failed corrections, use /clear and write a better prompt.
Unattended runs: five questions.
What does "done" look like?
How does it check its work?
What can it touch?
What stops it?
Who approves the result?
Effort level controls how much Claude thinks. Phrases such as "think hard" do not.
Application to First Mate
Use the interview pattern for the first requirements doc.
Put your STE rule and the safety principles in a short CLAUDE.md.
Put hard project rules in hooks, deny rules, or CI. Example: in the advisory phase, no code path can send engine commands. A CI check enforces this, not a prompt line.
Use an independent reviewer on all safety-critical code. This partly replaces a second engineer. It does not fully replace one. This is a solo-project risk.
Common pattern

The runtime system and the build process use the same split:

Deterministic enforcement for safety rules that must not bend.
Model judgment for everything else.

This split is a candidate principle for the requirements doc.

Gaps
Anthropic does not publish guidance for safety-critical, real-time, or marine systems.
For those areas, use COLREGs, NMEA 2000 / IEC 61162, and IEC 61508 functional safety concepts.
Sources
https://www.anthropic.com/engineering/building-effective-agents
https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
https://platform.claude.com/docs/en/test-and-evaluate/develop-tests
https://code.claude.com/docs/en/best-practices