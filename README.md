# Europe Tender Radar

A working command-line tool for finding public procurement opportunities in Europe. It queries the official [Tenders Electronic Daily (TED) Search API](https://docs.ted.europa.eu/api/latest/search.html), ranks current notices against a company's capabilities, and writes a report linked to the original notice. A local Ollama model can answer questions about one retrieved notice with a source citation. There are no fabricated buyers, procurement records, or policies in this repository.

The included [14 December 2026 report](reports/2026-12-14-ai-notices.md) and [source snapshot](reports/2026-12-14-ai-notices.json) came from a live TED API request. They are dated records, not a feed that updates itself. Run a new search to see current notices.

## What it does

1. Queries TED using a publication date window and text phrase.
2. Preserves each publication number, buyer, country, notice type, deadline, description, and link.
3. Ranks notices with transparent BM25 lexical scoring against your own capability statement.
4. Creates a Markdown review queue. By default, it includes only notices with a future deadline; you can include notices whose deadline is missing.
5. Lets a local tool-calling agent search and inspect saved notices. Its output is the sourced records rather than unchecked model prose.
6. Optionally asks a local Ollama model about a selected notice. The answer must cite that notice and is marked for human review.

## Run

Requires Python 3.10+ and internet access for a new TED search. Search and ranking use the standard library.

```bash
python tender_radar.py search \
  --keyword "artificial intelligence" \
  --capabilities "AI adoption governance machine learning deployment data integration" \
  --since 2026-12-01 --until 2026-12-14 \
  --min-score 2 \
  --output reports/current-ai-notices.json
```

The command writes both JSON and Markdown (`reports/current-ai-notices.md`). Use current dates for a current run. `--min-score` is a lexical relevance filter, not a qualification or eligibility judgement. Review the notice's full documents, procurement rules, and deadline before pursuing it. TED can return notices in multiple languages; this tool prefers English fields when available and otherwise retains the source language.

For a cited answer about a notice in the saved search, start [Ollama](https://docs.ollama.com/api/generate), install a local model, and run:

```bash
ollama pull qwen3:0.6b
python tender_radar.py brief \
  --snapshot reports/2026-12-14-ai-notices.json \
  --notice 847873-2026 \
  --question "What services does the buyer seek, and what deadline is stated?"
```

The archived snapshot makes that command reproducible. Replace the snapshot and notice number with a current search result for current information. The model receives only the selected notice fields. The tool checks the notice citation; it cannot guarantee that every generated claim is correct. The answer remains a draft.

To let the local model select a read-only research tool, run:

```bash
python tender_radar.py agent \
  --snapshot reports/2026-12-14-ai-notices.json \
  --question "Inspect TED notice 847873-2026 and show its buyer and services"
```

The agent can call `search_notices` and `get_notice`; the application bounds its turns and tool calls. It returns only the records it actually inspected, so a model statement cannot turn into a sourced fact. It has no bid submission or messaging tool.

## Verification

```bash
python -m unittest discover -v
```

Tests use the archived real TED response, so CI needs no live network call or Ollama service. The live search, local RAG brief, and tool agent were also run on 14 December 2026. The published report highlights [TED notice 847873-2026](https://ted.europa.eu/en/notice/847873-2026/html), an AI adoption and capability services procurement from Technology Ireland ICT Skillnet.

## Limits

- The search uses TED's first result page, up to 250 notices. Narrow the date and keyword for larger result sets.
- The ranker is lexical and may miss a relevant notice phrased in another language or rank a tangential notice highly.
- A deadline from the API may refer to a lot or purchasing system. Check the full notice before acting.
- The local model is optional; its citation check proves the notice identifier was used, not the truth of every sentence.
- The tool does not submit bids or contact buyers.

TED documentation: [Search API](https://docs.ted.europa.eu/api/latest/search.html), [search field list](https://docs.ted.europa.eu/ODS/latest/reuse/field-list.html), [direct notice links](https://ted.europa.eu/en/simap/developers-corner-for-reusers).
