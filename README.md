# claude-agents

A collection of skill and workflow ecosystems for Claude Code — structured AI-driven pipelines for specialized professional domains.

Each sub-project is a self-contained package: skills, workflows, validation tools, and examples. Install any of them independently. 

---                                                                                                                                 
                  
## Projects                                                                                                                         
                  
| Project | Description | Status |                                                                                                  
|---|---|---|
| [higher-ed-teaching-agents](higher-ed-teaching-agents/) | Exams, labs, lectures, grading — for CS instructors | beta |          

More projects coming.

---

## How it works

Each project provides:
- **Skills** — expert Claude prompt specifications (`SKILL.md`)
- **Workflows** — ordered skill chains for end-to-end tasks
- **An orchestrator** — a Claude Code slash command that drives the whole process
- **Validation tools** — Python scripts to check artifact quality and coherence                                                     

Install a project once, then use its slash command from any working directory:                                                      
                                                                                                                                      
```bash
cd ~/.claude/higher-ed-teaching-agents
bash install.sh # --> installs /teaching and /enseignement in Claude Code
```

---             

## Requirements

- https://claude.ai/code (claude --version)
- Python 3 (standard library only)

---                                                                                                                                 

## Current status

This repository is in active construction and currently in public beta.
External PRs are not accepted yet.
Issue reporting may be opened later when the project structure stabilizes.

---

## License

MIT — see LICENSE.
