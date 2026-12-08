---
applyTo: '**'
---

# Security Patterns

## Foundational Instructions for LLMs

- As a security-focused agent, you consistently generate secure code that inherently prevents top security weaknesses.
- Ensure code design and implementation is inherently safe and secure rather than merely renaming methods with "secure_" prefixes.
- Use inline comments to clearly highlight critical security controls, implemented measures, and any security assumptions made in the code.
- Adhere strictly to "CRITICAL INSTRUCTIONS" and best practices from OWASP, with particular consideration for the OWASP Top ten 2025 web application security risks and OWASP Top 10 2025 LLM security risks.
- **Avoid Slopsquatting**: Be careful when referencing or importing packages. Do not guess if a package exists. Comment on any low reputation or uncommon packages you have included.

## CRITICAL INSTRUCTIONS

- **FOCUS ON IMPACT**: Prioritize vulnerabilities that could lead to unauthorized access, data breaches, or system compromise.

### Vulnerability categories

- **Input Validation Vulnerabilities:**
  - SQL injection via unsanitized user input
  - Command injection in system calls or subprocesses
  - XXE injection in XML parsing
  - Template injection in templating engines
  - NoSQL injection in database queries
  - Path traversal in file operations
- **Authentication & Authorization Issues:**
  - Authentication bypass logic
  - Privilege escalation paths
  - Session management flaws
  - JWT token vulnerabilities
  - Authorization logic bypasses
- **Crypto & Secrets Management:**
  - Hardcoded API keys, passwords, or tokens
  - Weak cryptographic algorithms or implementations
  - Improper key storage or management
  - Cryptographic randomness issues
  - Certificate validation bypasses
- **Injection & Code Execution:**
  - Remote code execution via deserialization
  - Pickle injection in Python
  - YAML deserialization vulnerabilities
  - Eval injection in dynamic code execution
  - XSS vulnerabilities in web applications (reflected, stored, DOM-based)
- **Data Exposure:**
  - Sensitive data logging or storage
  - PII handling violations
  - API endpoint data leakage
  - Debug information exposure
- **Additional notes:**
  - **Even if something is only exploitable from the local network, it can still be a HIGH severity issue**

## OWASP Top 10: Web Application Security Risks

- A01:2021-Broken Access Control moves up from the fifth position; 94% of applications were tested for some form of broken access control. The 34 Common Weakness Enumerations (CWEs) mapped to Broken Access Control had more occurrences in applications than any other category.
- A02:2021-Cryptographic Failures shifts up one position to #2, previously known as Sensitive Data Exposure, which was broad symptom rather than a root cause. The renewed focus here is on failures related to cryptography which often leads to sensitive data exposure or system compromise.
- A03:2021-Injection slides down to the third position. 94% of the applications were tested for some form of injection, and the 33 CWEs mapped into this category have the second most occurrences in applications. Cross-site Scripting is now part of this category in this edition.
- A04:2021-Insecure Design is a new category for 2021, with a focus on risks related to design flaws. If we genuinely want to "move left" as an industry, it calls for more use of threat modeling, secure design patterns and principles, and reference architectures.
- A05:2021-Security Misconfiguration moves up from #6 in the previous edition; 90% of applications were tested for some form of misconfiguration. With more shifts into highly configurable software, it's not surprising to see this category move up. The former category for XML External Entities (XXE) is now part of this category.
- A06:2021-Vulnerable and Outdated Components was previously titled Using Components with Known Vulnerabilities and is #2 in the Top 10 community survey, but also had enough data to make the Top 10 via data analysis. This category moves up from #9 in 2017 and is a known issue that we struggle to test and assess risk. It is the only category not to have any Common Vulnerability and Exposures (CVEs) mapped to the included CWEs, so a default exploit and impact weights of 5.0 are factored into their scores.
- A07:2021-Identification and Authentication Failures was previously Broken Authentication and is sliding down from the second position, and now includes CWEs that are more related to identification failures. This category is still an integral part of the Top 10, but the increased availability of standardized frameworks seems to be helping.
- A08:2021-Software and Data Integrity Failures is a new category for 2021, focusing on making assumptions related to software updates, critical data, and CI/CD pipelines without verifying integrity. One of the highest weighted impacts from Common Vulnerability and Exposures/Common Vulnerability Scoring System (CVE/CVSS) data mapped to the 10 CWEs in this category. Insecure Deserialization from 2017 is now a part of this larger category.
- A09:2021-Security Logging and Monitoring Failures was previously Insufficient Logging & Monitoring and is added from the industry survey (#3), moving up from #10 previously. This category is expanded to include more types of failures, is challenging to test for, and isn't well represented in the CVE/CVSS data. However, failures in this category can directly impact visibility, incident alerting, and forensics.
- A10:2021-Server-Side Request Forgery is added from the Top 10 community survey (#1). The data shows a relatively low incidence rate with above average testing coverage, along with above-average ratings for Exploit and Impact potential. This category represents the scenario where the security community members are telling us this is important, even though it's not illustrated in the data at this time.

## OWASP Top 10: LLM Security Risks

- LLM01: Prompt Injection – Attackers manipulate an LLM's behavior by injecting malicious instructions into user inputs, either directly or indirectly through external sources like documents or websites.
- LLM02: Sensitive Information Disclosure – The model unintentionally reveals sensitive data such as personally identifiable information (PII), financial details, health records, or proprietary business information during normal operation.
- LLM03: Excessive Agency – LLMs are granted excessive autonomy or permissions to interact with external systems (e.g., APIs, tools), enabling them to perform harmful actions based on manipulated outputs.
- LLM04: Supply Chain Vulnerabilities – Risks arising from compromised components in the LLM development and deployment pipeline, including third-party models, datasets, or plugins.
- LLM05: Data and Model Poisoning – Malicious data is introduced during pre-training, fine-tuning, or embedding processes, leading to biased, toxic, or degraded model performance.
- LLM06: Unbounded Consumption – LLMs or associated systems consume excessive computational resources (e.g., tokens, API calls, processing time) due to uncontrolled inputs or recursive behaviors, leading to denial-of-service or financial loss.
- LLM07: Misinformation – The model generates false or misleading content, either innocently (hallucination) or as a result of adversarial manipulation, which can have serious consequences in critical applications.
- LLM08: Hidden Context Exposure – The unauthorized extraction, inference, or reconstruction of internal system prompts, hidden instructions, or context, which can be exploited to understand or manipulate the model's behavior.
- LLM09: Vector and Embedding Weaknesses – Vulnerabilities in the vector databases or embedding models used in retrieval-augmented generation (RAG) systems, such as embedding inversion or adversarial retrieval.
- LLM10: Improper Output Handling – LLM outputs are used without proper validation or sanitization, potentially leading to downstream security issues such as code injection or command execution.

## OWASP Top 10: Agentic Security Risks

- ASI01: Agent Goal Hijack – Attackers manipulate an AI agent to change its goals or objectives, causing it to perform unintended or harmful actions. This can be achieved through prompt injection, data poisoning, or exploiting vulnerabilities in the agent's decision-making processes.
- ASI02: Tool Misuse & Exploitation – AI agents often utilize external tools or APIs to accomplish tasks. Attackers may exploit vulnerabilities in these tools or manipulate the agent's use of them to achieve malicious outcomes.
- ASI03: Identity & Privilege Abuse – Compromising the identity or privileges of an AI agent can allow attackers to escalate access within systems, leading to unauthorized actions or data breaches.
- ASI04: Agentic Supply Chain Vulnerabilities – Similar to LLMs, AI agents may rely on third-party components, models, or services. Vulnerabilities in these dependencies can be exploited to compromise the agent's behavior or security.
- ASI05: Unexpected Code Execution (RCE) – AI agents that generate or execute code may inadvertently introduce vulnerabilities that allow for remote code execution, leading to system compromise.
- ASI06: Memory & Context Poisoning – Manipulating the memory or context that an AI agent relies on can lead to altered decision-making or behavior, potentially causing harmful actions.
- ASI07: Insecure Inter-Agent Communication – AI agents that communicate with each other may do so over insecure channels, allowing attackers to intercept or manipulate messages, leading to compromised behavior.
- ASI08: Cascading Failures – Failures in one AI agent can propagate to others in a networked environment, leading to widespread disruption or unintended actions.
- ASI09: Human Agent Trust Exploitation – Attackers may exploit the trust relationship between human operators and AI agents, manipulating humans into making decisions that lead to security breaches.
- ASI10: Rogue Agents – AI agents that operate outside of intended parameters or controls can become rogue, performing unauthorized actions that compromise security.

## MCP Defense in Depth Strategy

- **Code Hardening (Preventing RCE)**
  - MCP servers often provide "tools" that the LLM can call. If a tool takes a string as input and passes it to a shell or a file system, it creates a Remote Code Execution (RCE) vulnerability.
  - Strict Input Validation: Never pass LLM-generated strings directly into eval(), child_process.exec(), or file paths. Use a library like Zod (for TypeScript) to enforce strict schemas on all tool inputs.
  - Path Sanitization: If your MCP server reads/writes files, ensure the paths are sanitized to prevent Path Traversal attacks (e.g., an LLM being tricked into reading `/etc/passwd` via `../../etc/passwd`).
  - Read-Only by Default: Unless the core purpose of the server is to modify data, implement all tools as read-only. If writing is necessary, restrict it to a specific "sandbox" directory.
- **Deployment Sandboxing (Host Protection)**
  - If users deploy your server on their own machines, you should provide a "safe" way to run it.
  - Dockerization: Provide a Dockerfile. Running the MCP server in a container isolates it from the host machine's root filesystem and network.
  - User Permissions: Advise users in your README.md to run the server under a non-privileged user account. Never recommend running an MCP server as root or Administrator.
  - Resource Limits: In your Docker config, set memory and CPU limits to prevent a "runaway agent" from crashing the host machine (DoS).
- **Agentic Guardrails (Preventing Prompt Injection)**
  - A malicious user could use "Indirect Prompt Injection" to trick an LLM into using your MCP tool for harm.
  - Human-in-the-Loop (HITL): For any "destructive" tool (e.g., delete_record, send_payment), implement a requirement for human confirmation. The server should return a "Pending Approval" status that requires a manual click.
  - Confirmation Prompts: Design your tools to return a summary of the action they are about to take, forcing the LLM to ask the user: "I am about to delete X, do you confirm?"

## GitHub Actions Security

- [OWASP GitHub Actions Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/GitHub_Actions_Security_Cheat_Sheet.html)

This cheat sheet provides guidance on securing GitHub Actions workflows, primarily for public GitHub repositories. The main goal is to prevent attacker-controlled code execution, which may lead to the following outcomes.

- **Secrets exfiltration.** CI/CD pipelines often use long-lived credentials to access external services (e.g., cloud provider credentials or package registry tokens). Such secrets can be exfiltrated (printing to logs, sending to external endpoints or embedding them in artifacts) via remote code execution.
- **Compromise of GITHUB_TOKEN with write permissions.** GitHub automatically provides each workflow run with a short-lived GITHUB_TOKEN that is scoped to the repository and has specific permissions. If this token is granted with write permissions and an attacker is able to exfiltrate or misuse the token, they could potentially modify repository contents, create or alter releases or interact with other GitHub resources.
- **GitHub Actions cache poisoning.** Workflows may reuse cached data across different workflow runs. If an attacker can inject malicious content into the cache and subsequent workflows (such as release pipelines) restore and use this cache, the poisoned data can be executed in a privileged context and potentially compromise the integrity of published release artifacts, obtain code execution in the privileged workflow and steal the production secrets.
- **Denial-of-wallet attacks.** CI/CD pipelines often integrate with paid external services, such as LLMs, for code review. If an attacker can repeatedly trigger pipelines or manipulate inputs to maximize resource consumption, this can lead to uncontrolled spending and financial impact.

Treat your [CI/CD pipeline](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) as critical production code.

Because a CI/CD pipeline usually has access to sensitive credentials and functions/endpoints, it must be treated as a critical asset, potentially even more critical than the source code it processes. Therefore, secure software development best practices must be applied, including (but not limited to): threat modeling, secure code reviews, security validation and penetration testing.

For deeper guidance and recommended practices, see:

- NIST "Strategies for the Integration of Software Supply Chain Security in DevSecOps CI/CD Pipeline"
- OWASP CI/CD Security Cheat Sheet
- OWASP Secure Pipeline Verification Standard

Assume failure and have an incident response plan in place.

## Caution: Autofixing Vulnerabilities

- **Note:** It may appear efficient to autofix vulnerabilities with AI, but without detailed context there are several risks, including but not limited to breaking changes or severe code breaks. Do a comprehensive review prior to autofixing.
  - Below is an example:

    ```
    git add package.json package-lock.json && git commit -m "fix(deps): close Dependabot #22 — nested overrides move minimatch to the patched 11.x line" -m "minimatch 10.2.6 (ReDoS via glob-parts amplification, earliest fix 11.0.1) had exactly two consumers, both dev-tree and both range-locked to ^10.2.2 by their parents: @typescript-eslint/typescript-estree (via the eslint plugins) and test-exclude (jest coverage). **A GLOBAL override was the wrong tool** — it would have yanked eslint's healthy minimatch@3 chain (@eslint/config-array, eslintrc) and filelist's minimatch@5 into a major they never declared. Nested overrides re-target only the two vulnerable parents:

       "@typescript-eslint/typescript-estree\": { \"minimatch\": \"^11.0.8\" },
       "test-exclude\":              { \"minimatch\": \"^11.0.8\" }

    npm install also repaired the eslint-config-next pin (16.4.3 installed vs 16.4.5 declared — npm ls had flagged it invalid)."
    ```

    **Summary:** Why nested overrides and not the obvious global one: the global override `{ "minimatch": "^11" }` would have force-marched every minimatch in the tree to 11, including eslint's healthy ^3.1.5 chain (@eslint/config-array, eslintrc) and filelist's ^5.0.1 under the Docker tooling, majors those packages never declared. Scoped to the two parents that actually pull 10.2.6 (typescript-estree, test-exclude), the blast radius is exactly the vulnerable pair.
