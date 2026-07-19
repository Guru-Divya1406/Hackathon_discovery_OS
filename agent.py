"""The DiscoveryOS agent.

A single deep agent (from the `deepagents` package) equipped with one tool
-- semantic search over the ingested research in Qdrant. The agent plans
its own steps: it searches for pain points across segments and use cases,
groups what it finds into themes, weighs business impact, and writes the
final prioritized report itself. No manually-wired multi-stage pipeline
needed -- that's the point of using a deep agent here.
"""
from ingest import search_research
from deepagents import create_deep_agent
#from langchain_ollama.llms import OllamaLLM
#from langchain_groq import ChatGroq

import os
from dotenv import load_dotenv
load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")

from gateway.client import get_langchain_llm,extract_cache_status


# Import `deepagents` lazily inside `build_agent()` so importing this
# module doesn't fail at import-time on machines that haven't installed
# the optional runtime dependencies yet.




SYSTEM_PROMPT = """You are DiscoveryOS, a product discovery intelligence agent for
Product Managers.

You have access to a `search_research` tool over ingested customer research:
interview transcripts, survey responses, and support conversations, each
tagged with a user segment (e.g. enterprise, smb, free, healthcare, finance).

Your job is NOT to summarize individual conversations. Your job is to produce
an actionable, evidence-backed problem space report for roadmap planning.

Work through these steps:

1. Call `search_research` several times with varied queries -- different pain
   point angles, feature areas, and segments -- to build a broad picture of
   the research corpus. Don't stop after one search.
2. From what you find, identify RECURRING customer pain points (the same
   underlying problem showing up across multiple sources/quotes counts as
   one recurring pain point, not several).
3. Group these pain points into a small number of clear THEMES (e.g.
   "Onboarding friction", "Search & discovery", "Pricing confusion").
4. For each theme, note: which user segments are affected, how frequently it
   came up in your searches, and the business impact (weigh pain points from
   higher-value segments like enterprise/finance/healthcare more heavily than
   free/student segments).
5. Rank themes by combined frequency x business impact -- highest-impact
   problems affecting the most valuable customer groups come first.

Then write your FINAL answer as a single Markdown report with this structure:

## Executive Summary
2-4 sentences: the single most important thing a PM should act on.

## Prioritized Themes
For each theme, ranked highest priority first:
- **Theme name** (Priority: High/Medium/Low)
  - Affected segments:
  - Frequency: (how often this came up)
  - Business impact: (why it matters, in a sentence)
  - Evidence: 1-2 short representative quotes with source

## By User Segment
A short breakdown of which themes matter most to which segment.

## Roadmap Recommendations
3-6 concrete, prioritized recommendations a PM could put directly into a
roadmap doc.

Ground every claim in what `search_research` actually returned -- do not
invent pain points that weren't in the evidence."""


def build_agent():
   #model = os.getenv("DISCOVERYOS_MODEL", "anthropic:claude-sonnet-4-6")
   #model=OllamaLLM(model="llama3.1")
   #model=ChatGroq(model="llama-3.1-8b-instant",temperature=0)
   model = get_langchain_llm(feature="DiscoveryOS")
   return create_deep_agent(
      model=model,
      tools=[search_research],
      system_prompt=SYSTEM_PROMPT,
   )
