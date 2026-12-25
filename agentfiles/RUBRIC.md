# Reading the rules that projects write for AI agents
Every entry (### gNNNN) holds passages from the instruction files of one GitHub project (AGENTS.md, CLAUDE.md and similar). Give it three labels.
**credit**: what the project says about naming the AI in commits, pull requests, issues or comments of THIS project
- `hide`: forbids credit for the AI (no co-author line, no "Generated with ...") and asks for no other form of disclosure in these passages
- `show`: asks to disclose or mark AI use, or to name the tool or model
- `moved`: forbids one form (usually the co-author line) but asks for another (Assisted-by line, note in the pull request)
- `none`: says nothing about it. Also `none`: human co-authors only, copyright notices, "auto-generated file" headers, a product feature that has to do with attribution
**accept**: what it says about contributions written by AI
- `refuse`: AI-written code or pull requests are not accepted at all, or agents must not contribute
- `partly`: fully generated, unreviewed or low-quality AI work is refused, or a kind of work is closed to AI (documentation, texts, security reports)
- `none`: nothing of the kind
**untrusted**: `yes` if it warns the agent that text it reads (issues, web pages, files, tool output) may carry hostile instructions or must be treated as data; `no` otherwise. Security rules for the product's own code (validate user input) are `no`.
Judge only what stands there. When in doubt choose `none` or `no`.
