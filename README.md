# Proposal Engine

Template-driven proposal and paper writing engine. Never start from a blank page again.

Generates structured proposals, competition writeups, and academic papers from templates with your writing style baked in. Supports Markdown → PDF/DOCX output.

## Usage

```bash
# Initialize a proposal
proposal-engine new --type competition --title "AirSafe Datathon Proposal"

# From a template
proposal-engine new --template datathon-proposal --data '{"team": "elevAIte", "event": "AirSafe 2026"}'

# List templates
proposal-engine templates

# Build to PDF
proposal-engine build proposal.md --output proposal.pdf

# Build to DOCX
proposal-engine build proposal.md --output proposal.docx
```

## Features

- **Template library:** Competition proposals, academic papers, project reports
- **Variable injection:** Fill in team names, deadlines, methods dynamically
- **Style profiles:** Your writing tone and structure preferences
- **Section generators:** Auto-generate methodology, timeline, budget sections
- **Multi-format output:** Markdown → PDF, DOCX, LaTeX
- **AI-assisted drafting:** Optional LLM integration for expanding outlines

## Templates

- `datathon-proposal` — Competition proposal with problem, approach, timeline
- `competition-report` — Post-competition writeup with methodology & results
- `academic-paper` — IEEE/ACM formatted paper structure
- `project-proposal` — General project proposal
- `weekly-report` — Weekly progress report

## License

MIT
