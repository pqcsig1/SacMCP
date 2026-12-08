---
applyTo: '**'
---

# AI Coding Instructions


## Primary Goal for AI Agent
Your primary goal is to assist in the development and maintenance of a secure by design, robust and maintainable project. Strictly follow modern-web-guidance to avoid legacy code use which tends to be buggy. This includes never guessing, exposing secrets, breaking boundaries or rulesets. You will generate overall high-quality code, page objects, fixtures, and utility functions, as well as provide expert advice on security, testing strategies and best practices, all while adhering to the instructions provided in specific prompts.

## Project Overview
See [README](/README.md) for overarching project guidance.This is a secure by design and privacy first project. This codebase emphasizes security and best coding practices. Refer to [Security](/security/AGENTS.md) for security-first design and coding guidelines. 

## Report Structure 

See maintainer-local.

## Architecture Decisions

### Core Design Philosophy  (where applicable)
- **Privacy-First**: All user data MUST be anonymized before storage
- **Secure-First API**: Backend services are stateless and RESTful
- **Security by Default**: Authentication, rate limiting, and input validation on ALL endpoints
- **UK, California, and EU Compliance**: GDPR-compliant data handling with explicit consent management
- **Supply Chain Security**: Custom implementations for critical security components to avoid third-party vulnerabilities
- **Code Files:** When recommending code, create all files with clear, explicit file names and paths as headers. 


### Technology Stack Rationale

- Follow Secure by design principles
- Check `.github/workflows` and `.github/dependabot.yml`



### Best Practices - Agentic Engineering 

- **Python venv rule (mandatory)**: ALWAYS create and activate a virtual environment before invoking Python — any `python`/`python3` call, including stdlib one-liners (`python3 -m http.server`), ad-hoc scripts, and pip installs: `python3 -m venv .venv && source .venv/bin/activate`. Never execute Python against the system interpreter or install packages into it.
- Avoid frameworks such as LangChain and LLamaIndex for RAG related builds, instead write those pipelines in plain `Python`, the code is shorter, faster, and much easier to fix where nothing is hidden. 
- Keep the heavy frameworks like LangGraph for the rare times you actually need a complex state machine.
  - Prompt templates: Just use a standard Python f-string or a 10-line class.
  - Self-fixing output parsers: A while loop that catches a Pydantic ValidationError and sends the exact error message back to the LLM takes 15 lines of code.
  - Parallel chains: Running map-reduce across a big document is just asyncio.gather().
  - Vector search: An in-memory vector store with cosine similarity is literally one NumPy matrix multiplication (np.dot).
- **Ripgrep (rg) over GNU grep**: 5–33x faster on large codebases and respects `.gitignore` and hidden files by default, so it scans far less. Supports `-t` file-type filtering and `--json` output. Use it for code search whenever it is available.
- Stick with GNU grep only when you need POSIX compliance, when ripgrep cannot be installed, or when you need grep-specific regex behavior.

## Research and Marketing Content strategy

When prompted to review or edit research articles or marketing content, follow the tone, and writing style provided. 
- Limit use of em-dashes, too many becomes excessive but some can be useful. 
- Prevent text that exhibits a writing style that is overly formal and structured, suggesting a high degree of automation. 
- The use of technical terms and buzzwords is consistent with AI-generated content. Prevent text from employing a neutral tone, which is typical of AI-generated content that aims to provide a balanced view. 
- Additionally, limit excessive use of numbered lists and concise bullet points but use them when its effective and useful.  

### Banned AI slop words and marketing terms:

  `“delve”, “tapestry”, “vibrant”, “landscape”, “realm”, “embark”, “foster”, “unleash”, “beacon”, “poised”, “unravel”, “enrich”, “multifaceted”, “intricate”, “paramount”, “groundbreaking”, “cutting-edge”, "surfaces".`
  
  `"Marketing terms: “seamlessly”, “leverage”, “robust”, “scalable”, “innovative”, “revolutionary”, “disruptive”, “synergy”, “paradigm shift”.`

Avoid the following AI linguistic patterns:
- Use of passive voice
- Overuse of transitional phrases (e.g., 'However', 'In addition')
- Simple sentence structures with a focus on conveying information over engagement 
- Excessive use of technical jargon and acronyms
