from __future__ import annotations

from pathlib import Path
import re


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
REFERENCE_PATH = REPOSITORY_ROOT / "docs" / "references" / "agent-building-best-practices.md"
CANONICAL_SOURCES = {
    "anthropic-architecture-pdf": "https://resources.anthropic.com/hubfs/Building%20Effective%20AI%20Agents-%20Architecture%20Patterns%20and%20Implementation%20Frameworks.pdf",
    "anthropic-tools": "https://www.anthropic.com/engineering/writing-tools-for-agents",
    "anthropic-context": "https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents",
    "openai-guide": "https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/",
    "openai-context": "https://openai.github.io/openai-agents-python/context/",
    "langchain-agents": "https://docs.langchain.com/oss/python/langchain/agents",
    "langchain-tools": "https://docs.langchain.com/oss/python/langchain/tools",
    "langchain-context": "https://docs.langchain.com/oss/python/langchain/context-engineering",
    "langgraph-workflows": "https://docs.langchain.com/oss/python/langgraph/workflows-agents",
    "react-paper": "https://arxiv.org/abs/2210.03629",
    "harness-engineering": "https://lilianweng.github.io/posts/2026-07-04-harness/",
    "anthropic-agent-evals": "https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents",
    "openai-eval-best-practices": "https://developers.openai.com/api/docs/guides/evaluation-best-practices",
    "openai-agent-evals": "https://developers.openai.com/api/docs/guides/agent-evals/",
    "google-agent-observability": "https://google.github.io/agents-cli/guide/observability/",
    "google-bigquery-agent-analytics": "https://google.github.io/agents-cli/guide/observability/bq-agent-analytics/",
    "langfuse-evaluation-concepts": "https://langfuse.com/docs/evaluation/core-concepts",
    "langfuse-annotation-queues": "https://langfuse.com/docs/evaluation/evaluation-methods/annotation-queues",
    "anthropic-fold-subagents": "https://claude.com/blog/building-agents-when-to-fold-subagents-into-your-main-agent-loop",
    "anthropic-ideas-to-agents": "https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents",
    "anthropic-safety-evals": "https://www.anthropic.com/news/building-strong-safety-evaluations",
    "anthropic-agent-memory": "https://www.anthropic.com/research/components-of-agent-memory",
    "mcp-2026-07-28": "https://blog.modelcontextprotocol.io/posts/2026-07-28/",
    "hamel-judges-as-classifiers": "https://arize.com/blog/ai-evals-are-a-data-science-problem-what-most-teams-get-wrong/",
    "anthropic-support-agent": "https://platform.claude.com/docs/en/about-claude/use-case-guides/customer-support-chat",
    "tau2-bench": "https://github.com/sierra-research/tau2-bench",
    "typesafe-jev-docs": "https://docs.typesafe.ai",
    "raschka-jev": "https://magazine.sebastianraschka.com/p/classifier-history-and-jev",
    "pipecat-jev": "https://docs.pipecat.ai/api-reference/server/classifiers/jev",
    "anthropic-ticket-routing": "https://platform.claude.com/docs/en/about-claude/use-case-guides/ticket-routing",
    "encoders-vs-prompting": "https://arxiv.org/abs/2602.06370",
    "hf-distillation": "https://huggingface.co/blog/synthetic-data-save-costs",
    "intercom-fin-procedures": "https://www.intercom.com/help/en/articles/12495167-fin-procedures-explained",
    "intercom-fin-guidance": "https://www.intercom.com/help/en/articles/10560969-fin-guidance-best-practices-and-examples",
    "intercom-fin-testing": "https://www.intercom.com/help/en/articles/14077180-evals-vs-simulations-vs-batch-tests-vs-previews",
    "intercom-fin-cli": "https://www.intercom.com/help/en/articles/14497543-getting-started-with-the-fin-cli",
    "intercom-fin-agent-api-mcp": "https://www.intercom.com/help/en/articles/15481203-fin-agent-api-mcp-server",
    "intercom-fin-metrics": "https://www.intercom.com/help/en/articles/15599377-update-to-fin-performance-metrics",
    "intercom-fin-reranker": "https://fin.ai/research/how-we-built-a-world-class-reranker-for-fin/",
    "openai-agents-api": "https://openai.com/index/introducing-the-agents-api/",
    "mcp-authorization": "https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization",
    "mcp-security": "https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices",
    "mcp-build-server": "https://modelcontextprotocol.io/docs/develop/build-server",
    "mcp-python-sdk-migration": "https://py.sdk.modelcontextprotocol.io/migration/",
    "mcp-inspector": "https://modelcontextprotocol.io/docs/tools/inspector",
    "mcp-registry": "https://modelcontextprotocol.io/registry/about",
    "claude-code-mcp": "https://code.claude.com/docs/en/mcp",
    "claude-api-mcp-connector": "https://platform.claude.com/docs/en/agents-and-tools/mcp-connector",
    "anthropic-tool-search": "https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool",
    "anthropic-code-execution-mcp": "https://www.anthropic.com/engineering/code-execution-with-mcp",
    "claude-ai-custom-connectors": "https://claude.com/docs/connectors/custom/add-unlisted",
    "openai-mcp": "https://developers.openai.com/api/docs/guides/tools-connectors-mcp",
    "langchain-mcp": "https://docs.langchain.com/oss/python/langchain/mcp",
    "intercom-fin-mcp": "https://fin.ai/help/en/articles/13976067-add-mcp-connectors-for-popular-apps-or-custom-mcps",
}

CONSUMERS = (
    ".claude/skills/agent-architecture-planner/SKILL.md",
    ".claude/skills/agent-behavior-review/SKILL.md",
    ".claude/skills/agent-self-improvement/SKILL.md",
    ".claude/skills/agent-online-eval-planner/SKILL.md",
)

REQUIRED_TOPICS = (
    "## Choosing the simplest architecture",
    "## Choosing a model for each decision",
    "## Workflow and agent patterns",
    "## Tool design",
    "## MCP servers",
    "## Context and memory",
    "## Evaluation and observability",
    "## Building on a hosted agent platform",
    "## Safety, control, and failure recovery",
    "## Eval-grounded harness improvement",
    "## Recommendation checklist",
)


def read_reference() -> str:
    return REFERENCE_PATH.read_text(encoding="utf-8")


def markdown_urls(text: str) -> list[str]:
    return re.findall(r"\[[^\]]+\]\((https?://[^)]+)\)", text)


def test_canonical_source_inventory_has_stable_links_and_access_dates() -> None:
    reference = read_reference()
    source_section = reference.split("## Source inventory", 1)[1]

    assert set(markdown_urls(source_section)) == set(CANONICAL_SOURCES.values())
    for source_id, url in CANONICAL_SOURCES.items():
        assert markdown_urls(source_section).count(url) == 1, source_id
        row = next(line for line in source_section.splitlines() if url in line)
        assert re.search(r"\| 2026-12-15 \|$", row), source_id


def test_reference_uses_public_paths_and_does_not_duplicate_the_canonical_pdf() -> None:
    reference = read_reference()
    lowered = reference.lower()

    assert "/users/" not in lowered
    assert "downloads/" not in lowered
    assert "file://" not in lowered
    assert "localhost" not in lowered
    assert "https://www.anthropic.com/engineering/building-effective-agents" not in reference
    assert reference.count(CANONICAL_SOURCES["anthropic-architecture-pdf"]) == 1


def test_reference_covers_required_agent_building_topics() -> None:
    reference = read_reference()

    for heading in REQUIRED_TOPICS:
        assert heading in reference

    required_guidance = (
        "model call",
        "single agent",
        "multi-agent",
        "sequential",
        "parallel",
        "evaluator-optimizer",
        "held-out",
        "trajectory",
        "human approval",
        "idempotent",
        "context window",
        "accept, reject, or inconclusive",
        "offline evaluation",
        "online evaluation",
        "random sample",
        "jev",
        "escalation",
        "chance-corrected",
        "streamable http",
        "token passthrough",
    )
    for phrase in required_guidance:
        assert phrase in reference.lower()


def test_each_source_and_consumer_is_represented_exactly_once() -> None:
    reference = read_reference()

    for source_id in CANONICAL_SOURCES:
        assert reference.count(f"`{source_id}`") == 1
    for consumer in CONSUMERS:
        assert reference.count(f"`{consumer}`") == 1


def test_existing_consuming_skills_link_to_the_reference() -> None:
    relative_reference = "docs/references/agent-building-best-practices.md"

    for consumer in CONSUMERS:
        consumer_path = REPOSITORY_ROOT / consumer
        if consumer_path.exists():
            assert relative_reference in consumer_path.read_text(encoding="utf-8"), consumer
