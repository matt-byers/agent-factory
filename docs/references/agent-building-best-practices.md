# Agent-Building Best Practices

Last verified: 2026-12-15

This maintained reference turns the source inventory below into decision guidance for architecture planning, behavior review, and evidence-driven improvement. It is guidance, not a substitute for current provider documentation or evaluation against the target use case. Recommendations should cite the relevant source marker, requirement or evidence, expected effect, and acceptance eval.

## Choosing the simplest architecture

Choose the least autonomous shape that can reliably satisfy the measured outcome. Complexity is a cost in latency, tokens, failure modes, security surface, and diagnosis effort; add it only when representative evals expose a limitation in the simpler shape. [S1] [S4]

1. Use a model call when one bounded inference can produce a verifiable result and no environment interaction or adaptive control flow is needed. If the result is a choice from a closed set, consider a classification model before a generative one (see "Choosing a model for each decision").
2. Use a workflow when the steps, branches, and stopping conditions are known in advance. Keep deterministic routing, validation, retries, and state transitions in code.
3. Use a single agent when the task requires dynamic tool choice, recovery, or an unpredictable number and order of steps within one coherent domain.
4. Use a multi-agent system only when eval evidence shows that one agent cannot manage separable domains, parallel exploration, tool overload, or context boundaries. Define why each agent exists, what it owns, and how its output is verified.

Default to one agent loop that loads skills, tools, and reference material on demand. Treat each subagent as a hypothesis to test: fold it back into the main loop unless evals show measurable context bloat, useful parallelism, tool confusion, or a need for independent verification. [S19]

Start with a capable model to establish a quality baseline, then test whether smaller or faster models can meet each call's acceptance criteria. Keep model, prompt, tools, and policy modular so they can evolve independently. [S1] [S4]

Escalating architecture must produce a measurable benefit over its predecessor. Compare task success, safety, latency, token and provider cost, recovery rate, and operator burden on the same held-in and held-out cases. If the benefit is absent or inconclusive, retain the simpler design.

## Choosing a model for each decision

Pick the model per decision, not per agent. Many steps inside an agent are closed-set decisions (route this message, is this action allowed, does this text pass a rule, which label applies) that do not need text generation. [S27] [S28] [S30] [S31]

| Use | When | Avoid when |
|---|---|---|
| Generative LLM | The output is text, the step needs multi-step reasoning, maths, dates or counting, labels are open-ended or change often, inputs are often out of scope, or each decision needs an explanation. | Volume is high and the label set is closed and stable. |
| Hosted classification model (Jev) | The answer is a choice, score, or yes/no over a closed set; there is little or no labelled data; many different questions are asked of the same input; latency or cost matters (about 0.1s per answer, input-only pricing). | The step needs generation, arithmetic, multi-hop reasoning, negation-heavy rules, or data that cannot leave our systems. |
| Trained classifier (encoder or embeddings plus a small head) | The task is high-volume and stable, and hundreds or more labels exist or can be produced by an LLM. Typically 10x to 1,000x cheaper and faster than an LLM at matching accuracy. | Labels are scarce or categories change often; it needs retraining and drift monitoring. |

Decide with evidence, not vendor claims: label a sample of real cases, run the current model and each candidate on the same cases, and compare accuracy per class, out-of-scope handling, latency, and cost. Independent benchmarks for Jev are few, so own-data comparison is mandatory before replacing an LLM step. [S28]

Common patterns:

- **Router or intent detection.** One choice question over the intents, plus a companion yes/no question asking whether any option fits, so code can detect "none of these". [S27]
- **Check hook on a tool call.** A yes/no or choice question before or after an action (allow, needs approval, block). Use a stricter threshold for riskier actions. Deterministic validators still run first.
- **Grader sub-questions.** Split a rubric into separate binary or score questions and combine them in code. Calibrate against expert labels like any other grader.
- **Screen first.** A cheap classification gate decides whether an expensive LLM step runs at all.
- **Confidence threshold with fallback.** Act on the probability of the chosen option, check the runner-up, and send the uncertain band to an LLM or a person. Starting points to tune on own data: act above 0.7 and reject below 0.3 for yes/no; human review below about 0.67 for choices and 0.9 or more for high-stakes actions. [S27]
- **Distillation.** Use an existing LLM's labels as training data for a trained classifier once volume justifies it; keep the LLM for the low-confidence remainder. [S32]

Jev rules:

- Always include an "other" or "none" option, or the companion yes/no question. Forced choice produces confident wrong answers on out-of-scope input. [S27]
- Pin a versioned model id (for example `jev-1.14.0`) when thresholds are tuned; aliases move without notice. Log the model id from every response. [S29]
- Shuffle option order in evals and check answers are stable; there is a first-option bias. Do maths, counting, and dates in code. Filter the input to the relevant fields first. [S27]
- Treat the input as untrusted; Jev does not assume it is hostile. Check data handling before sending personal or will data: zero data retention is an enterprise-plan feature. [S27]

JEPA (Meta's joint embedding predictive architecture) is a different, research-stage family, mostly for images and video. It is not usable for text classification today.

## Workflow and agent patterns

Use patterns as composable control-flow tools, not as goals by themselves. [S1] [S6] [S9]

- Prompt chaining or a sequential workflow fits stages with linear dependencies and explicit intermediate checks. Stop early when a gate fails.
- Routing classifies an input and sends it to a specialized model, prompt, toolset, or workflow. Make the route set closed and test ambiguous and out-of-scope inputs.
- Parallel workflows fit independent subtasks or independent candidate generation. Bound fan-out and define deterministic aggregation, conflict handling, timeout, and partial-failure behavior.
- Orchestrator-worker systems fit tasks whose subtasks cannot be enumerated in advance. The orchestrator delegates bounded work; workers receive only the context and tools they need; the orchestrator verifies before synthesis.
- Evaluator-optimizer loops fit outputs with objective, repeatable evaluation criteria and meaningful revision headroom. Cap iterations and stop on success, no progress, cost limit, or evaluator failure.
- A single agent fits open-ended execution in one domain. Give it an explicit objective, constrained tools, state, budgets, and stopping conditions.
- Multi-agent coordination fits genuinely distinct domains or context partitions. Prefer centralized supervision when ownership and auditability matter; use decentralized collaboration only when peer coordination itself is necessary and can be evaluated.

LangChain agents run on LangGraph and are suitable when a standard tool-calling loop plus middleware is enough. Use LangGraph directly for custom state, durable execution, interrupts, or mixed deterministic and agentic nodes. In both cases, make state transitions and termination observable, and lower default step limits to a budget the task needs. [S6] [S9]

## Tool design

Tools are contracts between non-deterministic model behavior and deterministic systems. Design them around high-value agent tasks rather than mirroring every backend endpoint. A small set of distinct, composable tools is easier to select and evaluate than many overlapping tools. [S2] [S7]

- Give every tool one clear purpose and a name that distinguishes it from neighboring tools. Namespace large inventories consistently.
- Use strict, typed schemas; descriptive parameter names; domain vocabulary; realistic examples; and explicit constraints. Validate in code rather than relying on the model to obey prose.
- Return compact, decision-relevant data with stable field names. Offer bounded filtering, pagination, or concise and detailed response modes rather than flooding the context window.
- Return typed, actionable errors that explain whether the agent should correct input, retry, choose another action, or stop. Preserve machine-readable error identity.
- Make safe mutations idempotent where possible. Inject identity, authorization scope, and server-owned identifiers outside model-controlled arguments. Tool-visibility filters are not authorization; enforce access on the server. [S5]
- Separate reads from writes. Require human approval or an equivalent policy gate for destructive, irreversible, high-impact, or externally visible actions.
- Set timeouts, retry budgets, rate and cost limits, and output-size limits. Do not retry non-transient failures blindly.
- Test tool selection, valid and malformed arguments, empty and oversized results, permission failures, partial failures, duplicate calls, and recovery trajectories.

For large tool inventories, prefer on-demand tool search and programmatic tool calling (the model writes code that calls tools and returns only the result) over loading every definition into context. [S23] [S40]

MCP servers following the 2026-07-28 specification are stateless: state travels as explicit handles the model passes back as arguments, and a server can request confirmation in the middle of a call. Design tools so the handle, not hidden session state, carries continuity, and use in-call confirmation for consequential actions. [S23]

Tool quality is empirical. Prototype against realistic tasks, inspect raw calls and results, measure errors and unnecessary calls, and improve the schema, description, payload, or deterministic implementation before adding task-specific prompt patches. Validate improvements on held-out cases. [S2]

## Context and memory

Treat context as a finite attention budget whose value usually declines as irrelevant material accumulates. Supply the smallest coherent set of instructions, state, history, retrieved evidence, tool definitions, and tool results needed for the next decision. [S3] [S5] [S8]

Keep three concerns distinct:

- Runtime context is dependency and request data available to code and tools but not automatically shown to the model, such as authenticated identity, clients, and policy configuration.
- Model context is the prompt-visible message history, instructions, tool definitions, retrieved material, and current task state.
- Long-term memory is information persisted across runs and retrieved deliberately. It needs ownership, provenance, expiry, correction, privacy, and relevance rules.

Prefer selective retrieval, progressive disclosure, compaction, structured notes, and external state over retaining an ever-growing transcript. Preserve commitments, unresolved work, provenance, and identifiers needed for continuation when summarizing. Keep source data outside the context until it is relevant.

For long-term memory, save selectively, keep only a small index loaded every run, store pointers rather than copies of source data, and run a periodic offline review that corrects or deletes stale entries against transcripts. [S22]

Measure context changes with task success, retrieval precision, token use, latency, and failure trajectories. More context is not automatically safer or more capable. Treat retrieved content and tool output as untrusted data, delimit it from instructions, and prevent it from silently changing policy or tool authority.

## Evaluation and observability

Define success before architecture. Lock acceptance criteria before the build, and build representative cases from real tasks and production snapshots, risks, and boundary conditions; include deterministic checks, output rubrics, trajectory checks, and a realistic simulated user when interaction matters. Keep an inaccessible held-out set for selection control. [S2] [S10] [S12] [S13] [S20]

Keep evaluation mode separate from result destination. Offline evaluation runs a controlled agent version against a fixed dataset before release; it may execute locally or as a remote provider experiment. Online evaluation scores filtered or sampled live production traces without rerunning the target agent. Production monitoring observes live metrics and errors but is not automatically a behavioral eval. Use `docs/references/online-offline-evaluation.md` for the complete operational distinction. [S12] [S13] [S14] [S17]

Own eval content, not eval infrastructure. Hosted eval tooling can be withdrawn: OpenAI shut down its hosted Evals API and trace-grading dashboard on 2026-11-30. Keep cases, rubrics, and expected results in the repository in a portable format so they survive a provider change. [S13] [S14]

Evaluate both the result and the path:

- Outcome measures cover correctness, completeness, user value, safety, and required side effects.
- Trajectory measures cover tool choice, arguments, ordering, state transitions, recovery, forbidden actions, and stopping behavior without demanding one exact path when several are valid.
- Operational measures cover latency, model and tool calls, token and provider cost, retries, errors, and human escalations.

Retain enough trace evidence to reproduce and assign failures: versioned prompt and model configuration, input, messages, tool calls and results, state transitions, errors, usage, timing, termination reason, and artifact identifiers. Redact secrets and sensitive data at the persistence boundary. Do not infer hidden reasoning from prose; diagnose observable decisions and effects. Score individual steps (one tool call or retrieval) as well as whole runs when a failure needs localising. [S17]

Use deterministic evaluators for contracts and invariants, structured rubrics for qualities that need judgment, and multiple trials when model variance can change the conclusion. Provider or harness failures are inconclusive evidence, not target-agent regressions.

Validate model graders like classifiers. [S21] [S24]

- Use narrow, binary pass or fail criteria rather than Likert scales. Split broad rubrics into separate checks.
- Use a grader model different from the agent under test, and keep it blind to which variant it is grading.
- Have domain experts label a set of cases, split it into development and held-out test portions, and report the grader's precision, recall, and chance-corrected agreement with the experts on the held-out portion. Aim for agreement close to expert-to-expert agreement.
- Size the suite for the decision: use at least about 100 items for multi-turn evals, run repeated trials, and report confidence intervals instead of single pass rates.

Rerun regression evals on every change that can shift behavior, including a model or provider version upgrade, and run a new agent in shadow mode on live traffic before it acts. [S20]

Plan online evaluation before the agent becomes operational. Bind each live evaluator to an offline requirement, the trace evidence it can actually observe, narrow filters, a sampling rate, a score floor, an expert-review policy, privacy constraints, and a feedback route. Do not deploy hidden reference answers, simulated-user private truth, or sealed held-out criteria into production graders. [S13] [S14] [S17]

Measure online evaluator coverage before interpreting quality. Preserve the eligible population, inspected count, fully scored count, missing or partial scores, evaluator errors, failures and per-evaluator aggregates. A bounded query result is not the population denominator. Use provider-native aggregation for large populations and keep content capture explicit and privacy-aware. [S15] [S16] [S17]

Combine score-floor failures with a bounded random sample of apparently passing traces for human calibration. Failure-only review cannot reveal grader false positives or agent failures missed by the grader. Use domain experts to calibrate automated judgments, inspect conversations, and assign failures to the agent, evaluator, provider/instrumentation, or missing eval coverage. Promote reviewed production failures into held-in regression cases; never directly into held-out coverage. [S12] [S13] [S18]

### Customer-support agents

- Measure verified resolution: explicit customer confirmation, or no repeat contact on the same issue within a set window. Do not count a conversation as resolved because the customer went quiet. Vendor resolution rates often include "assumed" resolutions, so check the definition and denominator before comparing. [S38]
- Treat escalation as its own eval: hand off when the agent should, and only then. Target escalation accuracy of 95% or more. [S25]
- Ground static knowledge in retrieval and live account data in tools; never let the agent answer account questions from articles. [S25]
- Test reliability across repeated runs of the same conversation with a simulated user, not single runs. [S26]

## Building on a hosted agent platform

When the agent runs inside a vendor platform (for example Intercom Fin), the vendor owns the model, retrieval, and much of the loop. Agent-building work shifts to the surfaces the platform exposes, and the eval plan must account for what the platform's own tooling cannot see. [S33] [S35] [S39]

What we control in Fin, and where each kind of instruction belongs: [S33] [S34]

- **Guidance:** short rules for tone, clarifying questions, scope, and which content to use. Write "if, when, then" rules addressed to the agent, one goal per rule, pair every "don't" with an alternative, and avoid contradictions. Do not use guidance to hide content; remove it from the agent's available content instead.
- **Procedures:** precise multi-step processes in plain language, with conditions, code steps, sub-procedures, data connectors, and handoff rules. Steps run in sequence. Tasks are retired for new builds; build new flows as Procedures.
- **Content:** help articles and snippets for plain FAQs. One topic per heading, exact numbers and limits, audience stated.
- **Data connectors and MCP:** our own APIs. All authorization, validation, and rollback live on our side of the connector; the platform's instructions are not a security boundary.

What we do not control in Fin: the model, retrieval, reranking and chunking, the internal prompt, parallel tool calls, and some escalation behavior. Intercom's retrieval uses its own fine-tuned reranker, so content structure is the main retrieval lever. [S39]

Testing in Fin: [S35]

- Evals run multi-turn simulated conversations judged pass or fail by the vendor's model, and are the platform's regression suite. Procedure Simulations test one Procedure. Batch tests are retired. Runs come from a capped monthly allowance.
- The vendor's judge is not ours to calibrate, and simulations may not exercise our own APIs end to end. Where a decision depends on saved side effects, replay through the real channel or the Fin Agent API and grade our own system's state deterministically. [S37]
- Fin bills per outcome, including a Procedure that completes and hands off, so a replay suite has a direct cost. Budget it. [S38]

Keep platform configuration as code where the platform allows it. Intercom's Fin CLI can list, upload, and publish Procedures, guidance, data connectors, and simulations, with a dry-run mode, so Fin changes can be versioned, reviewed, and tied to eval results like any other harness change. [S36]

## Safety, control, and failure recovery

Autonomy must be bounded by code-owned policy. Use layered controls: least-privilege tools, authenticated server context, input and output validation, allowlists, sandboxing where appropriate, network and data boundaries, budgets, timeouts, maximum steps, and audit logs. [S1] [S4]

Place human approval before consequential actions when uncertainty or impact warrants it. The approval must show the intended action and material parameters, and the resumed run must bind approval to that exact action rather than accepting a generic confirmation.

Define explicit terminal states for success, safe refusal, human escalation, timeout, budget exhaustion, dependency failure, and unrecoverable tool error. Persist checkpoints only when replay is safe; use idempotency keys or reconciliation for side effects. Test interruption, resume, duplicate delivery, stale state, malformed tool output, and partial completion.

Assume external content can contain prompt injection. Keep instructions and evidence structurally separate, constrain which content may influence actions, and never grant authority merely because retrieved text requests it. Design to limit damage rather than relying on detection: guard the actions that can do harm (sending data out, following links, writing records), require consent before sensitive data leaves, and do not rely on an injection classifier alone.

## Eval-grounded harness improvement

Improve the harness through an evidence loop rather than accumulating instructions after every failure. The harness includes prompts, context assembly, tools and wrappers, control flow, model configuration, memory, skills, and subagent configuration. [S11]

1. Capture a reproducible failure with the smallest sufficient transcript, trace, state, and evaluator evidence.
2. Assign ownership to target-agent behavior, the eval, the harness, evidence quality, provider infrastructure, or the surrounding application. Do not propose a target-agent change for an externally owned failure.
3. Form one bounded hypothesis that connects the evidence to a harness surface and predicts an observable effect.
4. Prefer the smallest general fix: repair a deterministic contract, expose missing context, improve a tool, adjust control flow, or clarify a durable instruction. Avoid example-specific prompt patches unless the behavior is genuinely policy.
5. Run affected held-in cases first, then the protected held-out gate. Compare quality, safety, trajectory, latency, and cost against baseline.
6. Record the evidence and decide to accept, reject, or inconclusive. An inconclusive result cannot justify shipping the candidate.
7. Retain the full diagnostic evidence once and compact decision artifacts for repeated validation. Promote repeatable production failures into eval cases.

Review the harness itself for stale or contradictory instructions, missing tools, noisy context, ambiguous ownership, evaluator leakage, and incentives that reward the wrong outcome. Delete or consolidate guidance when a deterministic mechanism makes it redundant.

## Recommendation checklist

Every architecture, review, or improvement recommendation should answer:

- What requirement, eval result, transcript, or production trace motivates it?
- Which source rationale supports it, and where does project evidence override generic guidance?
- Why is the proposed shape no more complex than necessary?
- For each model call, why this model type (generative, hosted classifier, or trained classifier), and what own-data comparison supports it?
- Which agent-owned prompt, context, tool, workflow, state, model, memory, skill, or subagent surface changes?
- What surrounding-application or vendor-platform dependency remains external and unchanged?
- What observable benefit and possible regression are expected?
- Which deterministic test, held-in eval, and held-out eval will accept or reject it, and how was any model grader validated?
- What safety boundary, approval point, budget, stopping condition, and recovery behavior apply?
- What evidence and version metadata must be retained for diagnosis and rollback?

## Consumers

The canonical consumers are listed here before their implementation units create them. Once present, each skill must link directly to this reference and cite it when using its guidance:

- `.claude/skills/agent-architecture-planner/SKILL.md`
- `.claude/skills/agent-behavior-review/SKILL.md`
- `.claude/skills/agent-self-improvement/SKILL.md`
- `.claude/skills/agent-online-eval-planner/SKILL.md`

## Source inventory

The Anthropic PDF is the canonical architecture source; the similarly named engineering article is intentionally excluded to avoid duplicate ingestion. Access dates record the most recent link and guidance review. Vendor sources (S27, S29, S33 to S39) describe their own products; treat their performance claims as unverified until reproduced on our data.

| Marker | Source ID | Source and rationale | Accessed |
|---|---|---|---|
| S1 | `anthropic-architecture-pdf` | [Anthropic, *Building Effective AI Agents: Architecture Patterns and Implementation Frameworks*](https://resources.anthropic.com/hubfs/Building%20Effective%20AI%20Agents-%20Architecture%20Patterns%20and%20Implementation%20Frameworks.pdf) - architecture selection, modularity, single-agent and multi-agent patterns, workflows, observability, context, and governance. | 2026-12-15 |
| S2 | `anthropic-tools` | [Anthropic, *Writing effective tools for agents*](https://www.anthropic.com/engineering/writing-tools-for-agents) - task-oriented tools, schemas, context-efficient results, errors, and eval-driven tool improvement. | 2026-12-15 |
| S3 | `anthropic-context` | [Anthropic, *Effective context engineering for AI agents*](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) - finite attention, context selection, compaction, retrieval, and long-horizon operation. | 2026-12-15 |
| S4 | `openai-guide` | [OpenAI, *A practical guide to building agents*](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/) - agent foundations, model and tool selection, orchestration, guardrails, and human intervention. | 2026-12-15 |
| S5 | `openai-context` | [OpenAI Agents SDK, *Context management*](https://openai.github.io/openai-agents-python/context/) - local runtime context versus model-visible context, sessions, and why tool-visibility filters are not authorization. | 2026-12-15 |
| S6 | `langchain-agents` | [LangChain, *Agents*](https://docs.langchain.com/oss/python/langchain/agents) - agent as model plus harness, middleware, tools, state, structured output, deep agents, and step limits. | 2026-12-15 |
| S7 | `langchain-tools` | [LangChain, *Tools*](https://docs.langchain.com/oss/python/langchain/tools) - tool schemas, tool runtime context, state, stores, MCP namespacing, and tool-call control. | 2026-12-15 |
| S8 | `langchain-context` | [LangChain, *Context engineering in agents*](https://docs.langchain.com/oss/python/langchain/context-engineering) - model, tool, and lifecycle context strategies. | 2026-12-15 |
| S9 | `langgraph-workflows` | [LangGraph, *Workflows and agents*](https://docs.langchain.com/oss/python/langgraph/workflows-agents) - routing, parallelization, orchestrator-worker, evaluator-optimizer, and agent patterns. | 2026-12-15 |
| S10 | `react-paper` | [Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*](https://arxiv.org/abs/2210.03629) - interleaved reasoning and environment actions as an agent design and evaluation foundation. | 2026-12-15 |
| S11 | `harness-engineering` | [Lilian Weng, *Harness Engineering for Self-Improvement*](https://lilianweng.github.io/posts/2026-07-04-harness/) - eval-grounded diagnosis, bounded harness changes, validation, and compounding improvement. | 2026-12-15 |
| S12 | `anthropic-agent-evals` | [Anthropic, *Demystifying evals for AI agents*](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) - complementary automated evals, production monitoring, transcript review, human calibration, trace inspection, regression and capability suites. | 2026-12-15 |
| S13 | `openai-eval-best-practices` | [OpenAI, *Evaluation best practices*](https://developers.openai.com/api/docs/guides/evaluation-best-practices) - continuous evaluation, production-derived datasets, logging, task-specific metrics and human calibration. The hosted Evals API it describes shut down on 2026-11-30; the practices still apply. | 2026-12-15 |
| S14 | `openai-agent-evals` | [OpenAI, *Evaluate agent workflows*](https://developers.openai.com/api/docs/guides/agent-evals/) - inspecting traces and turning them into repeatable before-and-after checks. Replaces the trace-grading guide, whose dashboard shut down on 2026-11-30. | 2026-12-15 |
| S15 | `google-agent-observability` | [Google Agents CLI, *Observability*](https://google.github.io/agents-cli/guide/observability/) - production tracing, prompt-response logging, content-capture boundaries and online operational telemetry. | 2026-12-15 |
| S16 | `google-bigquery-agent-analytics` | [Google Agents CLI, *BigQuery Agent Analytics*](https://google.github.io/agents-cli/guide/observability/bq-agent-analytics/) - queryable production behavior, conversation grouping, error identification, dashboards and LLM-as-judge scoring, including Claude Agent SDK agents. | 2026-12-15 |
| S17 | `langfuse-evaluation-concepts` | [Langfuse, *Evaluation core concepts*](https://langfuse.com/docs/evaluation/core-concepts) - offline dataset experiments, online live-trace scoring, step-level scoring, alerts, and the production-to-dataset loop. | 2026-12-15 |
| S18 | `langfuse-annotation-queues` | [Langfuse, *Annotation queues*](https://langfuse.com/docs/evaluation/evaluation-methods/annotation-queues) - structured domain-expert review, score configuration, corrections and team annotation workflows. | 2026-12-15 |
| S19 | `anthropic-fold-subagents` | [Anthropic, *When to fold subagents into your main agent loop*](https://claude.com/blog/building-agents-when-to-fold-subagents-into-your-main-agent-loop) - one loop with on-demand skills and tools by default; keep a subagent only when evals show it helps. | 2026-12-15 |
| S20 | `anthropic-ideas-to-agents` | [Anthropic, *How Anthropic's engineers turn ideas into AI agents*](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents) - acceptance criteria before the build, evals from production snapshots, shadow mode, regression evals on every change. | 2026-12-15 |
| S21 | `anthropic-safety-evals` | [Anthropic, *Building strong safety evaluations*](https://www.anthropic.com/news/building-strong-safety-evaluations) - binary criteria, blind graders from a different model, chance-corrected expert agreement, sample sizes and confidence intervals. | 2026-12-15 |
| S22 | `anthropic-agent-memory` | [Anthropic, *The components of agent memory*](https://www.anthropic.com/research/components-of-agent-memory) - selective saves, a small always-loaded index, pointers over copies, offline review. | 2026-12-15 |
| S23 | `mcp-2026-07-28` | [Model Context Protocol, *2026-07-28 specification release*](https://blog.modelcontextprotocol.io/posts/2026-07-28/) - stateless servers with explicit handles, in-call input requests, cacheable ordered tool lists. | 2026-12-15 |
| S24 | `hamel-judges-as-classifiers` | [Arize, *AI evals are a data science problem* (Hamel Husain talk)](https://arize.com/blog/ai-evals-are-a-data-science-problem-what-most-teams-get-wrong/) - validate model judges like classifiers with labelled splits, precision and recall, and expert labelling. | 2026-12-15 |
| S25 | `anthropic-support-agent` | [Anthropic, *Customer support agent guide*](https://platform.claude.com/docs/en/about-claude/use-case-guides/customer-support-chat) - escalation accuracy targets, retrieval for static knowledge, tools for live account data. | 2026-12-15 |
| S26 | `tau2-bench` | [Sierra, *tau2-bench*](https://github.com/sierra-research/tau2-bench) - customer-support agent benchmark with a simulated user and repeated-run reliability. | 2026-12-15 |
| S27 | `typesafe-jev-docs` | [TypeSafe AI, *Jev documentation*](https://docs.typesafe.ai) - question types, API, limits, confidence thresholds, patterns, known weaknesses, versions and data handling. | 2026-12-15 |
| S28 | `raschka-jev` | [Sebastian Raschka, *Classifier history and Jev*](https://magazine.sebastianraschka.com/p/classifier-history-and-jev) - independent comparison of Jev with a fine-tuned encoder, and when a trained classifier wins. | 2026-12-15 |
| S29 | `pipecat-jev` | [Pipecat, *Jev classifier*](https://docs.pipecat.ai/api-reference/server/classifiers/jev) - production integration pinned to a model version so tuned thresholds hold; latency and option limits. | 2026-12-15 |
| S30 | `anthropic-ticket-routing` | [Anthropic, *Ticket routing guide*](https://platform.claude.com/docs/en/about-claude/use-case-guides/ticket-routing) - when an LLM beats traditional classifiers for routing. | 2026-12-15 |
| S31 | `encoders-vs-prompting` | [Valdes Gonzalez, *Cost-aware model selection*](https://arxiv.org/abs/2602.06370) - fine-tuned encoders match or beat LLM prompting on classification at 10x to 100x lower cost and latency. | 2026-12-15 |
| S32 | `hf-distillation` | [Hugging Face, *Synthetic data: save money, time and carbon*](https://huggingface.co/blog/synthetic-data-save-costs) - LLM-labelled data distilled into a small classifier with matching accuracy at a fraction of the cost. | 2026-12-15 |
| S33 | `intercom-fin-procedures` | [Intercom, *Fin Procedures explained*](https://www.intercom.com/help/en/articles/12495167-fin-procedures-explained) - what Procedures contain, their limits, and how they replace Tasks. | 2026-12-15 |
| S34 | `intercom-fin-guidance` | [Intercom, *Fin Guidance best practices*](https://www.intercom.com/help/en/articles/10560969-fin-guidance-best-practices-and-examples) - how to write guidance rules and what guidance cannot do. | 2026-12-15 |
| S35 | `intercom-fin-testing` | [Intercom, *Evals vs Simulations vs Batch tests vs Previews*](https://www.intercom.com/help/en/articles/14077180-evals-vs-simulations-vs-batch-tests-vs-previews) - Fin's testing tools, their scope, and the retirement of Batch tests. | 2026-12-15 |
| S36 | `intercom-fin-cli` | [Intercom, *Getting started with the Fin CLI*](https://www.intercom.com/help/en/articles/14497543-getting-started-with-the-fin-cli) - managing Fin configuration as code from a coding agent. | 2026-12-15 |
| S37 | `intercom-fin-agent-api-mcp` | [Intercom, *Fin Agent API MCP server*](https://www.intercom.com/help/en/articles/15481203-fin-agent-api-mcp-server) - calling Fin from outside, usable for external replay evals (beta). | 2026-12-15 |
| S38 | `intercom-fin-metrics` | [Intercom, *Update to Fin performance metrics*](https://www.intercom.com/help/en/articles/15599377-update-to-fin-performance-metrics) - resolution definitions, assumed resolutions, and outcome-based billing. | 2026-12-15 |
| S39 | `intercom-fin-reranker` | [Intercom, *How we built a world-class reranker for Fin*](https://fin.ai/research/how-we-built-a-world-class-reranker-for-fin/) - Fin's retrieval chain and its in-house fine-tuned reranker. | 2026-12-15 |
| S40 | `openai-agents-api` | [OpenAI, *Introducing the Agents API*](https://openai.com/index/introducing-the-agents-api/) - managed harness with compaction, tool search, and programmatic tool calling. | 2026-12-15 |
