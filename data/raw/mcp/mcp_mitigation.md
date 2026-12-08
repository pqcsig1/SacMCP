Enterprise-Grade Security for the Model Context
Protocol (MCP): Frameworks and Mitigation
Strategies - (old data, verify for updates)

Abstract—The Model Context Protocol (MCP), introduced
by Anthropic, provides a standardized framework for artificial
intelligence (AI) systems to interact with external data sources
and tools in real-time. While MCP offers significant advantages
for AI integration and capability extension, it introduces novel
security challenges that demand rigorous analysis and mitigation. This paper builds upon foundational research into MCP
architecture and preliminary security assessments to deliver
enterprise-grade mitigation frameworks and detailed technical
implementation strategies. Through systematic threat modeling
and analysis of MCP implementations and analysis of potential
attack vectors, including sophisticated threats like tool poisoning, we present actionable security patterns tailored for MCP
implementers and adopters. The primary contribution of this
research lies in translating theoretical security concerns into a
practical, implementable framework with actionable controls,
thereby providing essential guidance for the secure enterprise
adoption and governance of integrated AI systems.
Index Terms—Model Context Protocol (MCP), AI Security,
Zero Trust Architecture (ZTA), Tool Poisoning, Defense-in-Depth,
Operational Security, Secure AI Integration, API Security, AI
Governance.
I. INTRODUCTION
A. Background: The Model Context Protocol (MCP)
The Model Context Protocol (MCP) is a major step forward
in standardizing how AI models interact with the world around
them—giving them the ability to use tools and access real-time
data on the fly [1]. Foundational research, like the work by
Hou et al. [2], has laid out the basic components, how MCP
works, and some early security concerns. Building on that,
our focus shifts to what it takes to secure MCP in real-world,
enterprise-level deployments.
To understand the security implications of MCP, it is
essential to understand its fundamental architecture, which
comprises three key components:
• MCP Host: Refers to the AI application or environment
in which AI-driven tasks are performed and that operates
the MCP client. Examples include applications such as
Claude Desktop, and AI-driven integrated development
tools like Cursor for software development. The host integrates tools and data, enabling interaction with external
services through the MCP client and server.
This work is not related to the author’s position at Amazon Web Services.
• MCP Client: Serves as an intermediary in the host environment, facilitating communication between the MCP
host and MCP servers. It sends requests and seeks information about the available services of servers. Data
communication with servers is conducted securely and
reliably via the transport layer.
• MCP Server: Serves as a gateway that allows the MCP
client to interact with external services and execute tasks.
The MCP Server offers three essential functionalities:
– Tools: Allows the server to invoke external services
and APIs to execute tasks on behalf of the AI model.
– Resources: Exposes structured or unstructured
datasets (e.g., local files, databases, and cloud platforms) to the model. When a model needs specific
data (e.g., customer logs for a recommendation system), the server retrieves and processes it.
– Prompts: Are reusable templates managed by the
server to enhance model responses, maintain consistency, and simplify repeated actions.
As MCP moves from theory into production, strong and
scalable security becomes critical. Standard API security
practices remain important but are insufficient to address
the unique risks associated with MCP’s dynamic, tool-based
model. One example is ”tool poisoning”—a type of attack
where maliciously crafted tool descriptions trick AI models
into doing things they shouldn’t [3]. Our goal in this paper
is to go beyond identifying risks, offering actionable security
strategies that enterprises can implement to safeguard their
MCP systems.
B. The Broader Context: MCP Security and AI Governance
Securing protocols like MCP isn’t just a technical issue—
it’s closely tied to the bigger picture of AI governance
and responsible AI use. As AI systems become more autonomous and start interacting directly with external tools
and real-time data through things like MCP, making sure
those interactions are secure becomes absolutely essential. If
an MCP implementation is compromised, the consequences
can be severe—ranging from data leaks and unauthorized AI
actions to loss of user trust and real-world harm, particularly
when AI interacts with physical systems such as those in
industrial IoT (IIoT). As a result, securing MCP is essential to building trustworthy AI systems, especially in complex
enterprise environments. This paper contributes to that goal by
providing practical strategies to mitigate the unique security
risks introduced when AI systems interact with external tools.

II. SECURITY THREAT LANDSCAPE AND METHODOLOGY
A. Threat Modeling Methodology for MCP
Building upon our general risk identification approach [6],
we employ the MAESTRO framework [7] for comprehensive
threat modeling of AI systems as applied to MCP [8]. This
framework provides a systematic methodology by examining
potential vulnerabilities across seven specific layers of an AI
system’s architecture, allowing for a structured analysis of the
MCP security landscape.
1) MAESTRO Framework for MCP: The MAESTRO
framework examines AI system vulnerabilities across seven
distinct layers, each relevant to different aspects of MCP
security:
• L1 –Foundation Models: Concerns related to the underlying AI models, training data, and inherent vulnerabilities.
• L2 – Data Operations: Security of external data management and integration within MCP systems.
• L3 –Agent Frameworks: Vulnerabilities in agent logic,
protocols, and tool utilization mechanisms.
• L4 – Deployment Infrastructure: Security of hardware
and software environments hosting MCP components.
• L5 – Evaluation & Observability: Vulnerabilities in monitoring and diagnostic systems for MCP behavior.
• L6 – Security & Compliance: Issues related to access controls, policy enforcement, and regulatory requirements.
• L7 –Agent Ecosystem: Security challenges in interactions
with humans, external tools, or other agents.
By applying this layered approach to MCP, we can systematically identify and categorize threats across the entire protocol
stack, from underlying models to deployment infrastructure
and ecosystem interactions. Figure 1 illustrates the comprehensive threat categories.
2) Key Threat Categories by MCP Component: Using the
MAESTRO framework, we identified the following key threats
organized by MCP component:
MCP Server Threats
• Compromise and Unauthorized Access: Vulnerabilities in
deployment or security configurations that permit attacker
access (L4, L6).
• Exploitation of Functions: Vulnerable tools potentially
utilized to execute harmful operations (L3).
• Denial of Service: Server flooding through excessive
requests or autonomous agent loops (L3, L4).
• Vulnerable Communication: Interception or modification
of data between client and server (L3).
• Client Interference: Insufficient isolation allowing one
client’s behavior to affect others (L3).
• Data Leakage and Compliance Violations: Unauthorized
data exfiltration or regulatory violations (L2, L6).
• Insufficient Auditability: Inadequate logging restricting
detection and investigation of security events (L5).
• Server Spoofing: Malicious servers posing as legitimate
ones within the ecosystem (L7).
MCP Client Threats
• Impersonation: Attackers posing as legitimate clients to
gain unauthorized access (L3).
• Insecure Communication: Vulnerabilities leading to interception or data alteration during transmission (L3).
• Operational Errors: Schema inconsistencies between
client and server causing functional errors (L3).
• Unpredictable Behavior: Model instability prompting disruptive or unexpected requests (L1, L3).
MCP Host Environment Threats
• AI Model Vulnerabilities: Hallucinations, instability, or
specific exploits resulting in erroneous MCP utilization
(L1).
• Host System Compromise: General compromise of the
host system affecting MCP client security (L4, L6).
Data Sources and External Resources Threats
• Insufficient Access Control: Inadequate security measures
on underlying data sources enabling unauthorized access
(L6).
• Data Integrity Issues: Data drift or intentional tampering
leading to misleading results (L2).
• Data Exfiltration: Unauthorized extraction of confidential
information through compromised connections (L2).


Model Context Protocol (MCP): Landscape, Security Threats,
and Future Research Directions

2 BACKGROUND AND MOTIVATION
2.1 AI Tooling
Before the introduction of MCP, AI applications relied on various methods, such as manual API
wiring, plugin-based interfaces, and agent frameworks, to interact with external tools.

As shown in Figure 1, these approaches required integrating each external service with a specific API, leading to
increased complexity and limited scalability. MCP addresses these challenges by providing a
standardized protocol that enables seamless and flexible interaction with multiple tools.
2.1.1 Manual API Wiring. In traditional implementations, developers had to establish manual API
connections for each tool or service that an AI application interacted with. This process required
custom authentication, data transformation, and error handling for every integration. As
the number of APIs increased, the maintenance burden became significant, often leading to tightly
coupled and fragile systems that were difficult to scale or modify. MCP eliminates this complexity
by offering a unified interface, allowing AI models to connect with multiple tools dynamically
without the need for custom API wiring.
2.1.2 Standardized Plugin Interfaces. To reduce the complexity of manual wiring, plugin-based
interfaces such as OpenAI ChatGPT Plugins, introduced in November 2023 [37], allowed AI models
to connect with external tools through standardized API schemas like OpenAPI. For example, in
the OpenAI Plugin ecosystem, plugins like Zapier allowed models to perform predefined actions,
such as sending emails or updating CRM records. However, these interactions were often onedirectional and could not maintain state or coordinate multiple steps in a task. New LLM
app stores [62] such as ByteDance Coze [4] and Tencent Yuanqi [50] have also emerged, offering a
plugin store for web services. While these platforms expanded available tool options, they created
isolated ecosystems where plugins are platform-specific, limiting cross-platform compatibility
and requiring duplicate maintenance efforts. MCP stands out by being open-source and platformagnostic, enabling AI applications to engage in rich two-way interactions with external tools,
facilitating complex workflows.
2.1.3 AI Agent Tool Integration. The emergence of AI agent frameworks like LangChain [26] and
similar tool orchestration frameworks provided a structured way for models to invoke external tools
through predefined interfaces, improving automation and adaptability [55]. However, integrating
and maintaining these tools remained largely manual, requiring custom implementations and increasing complexity as the number of tools grew. MCP simplifies this process by offering a
standardized protocol that enables AI agents to seamlessly invoke, interact with, and
chain multiple tools through a unified interface. This reduces manual configuration and
enhances task flexibility, allowing agents to perform complex operations without extensive custom
integration.
2.1.4 Retrieval-Augmented Generation (RAG) and Vector Database. Contextual information retrieval
methods, such as RAG, leverage vector-based search to retrieve relevant knowledge from databases
or knowledge bases, enabling models to supplement responses with up-to-date information [11, 16].
While this approach addressed the problem of knowledge cutoff and improved model accuracy, it
was limited to passive retrieval of information. It did not inherently allow models to perform
active operations, such as modifying data or triggering workflows. For example, a RAG-based
system could retrieve relevant sections from a product documentation database to assist a customer
support AI. However, if the AI needed to update customer records or escalate an issue to human
support, it could not take action beyond providing textual responses. MCP extends beyond passive
information retrieval by enabling AI models to interact with external data sources and tools actively,
facilitating both retrieval and action in a unified workflow.

2.2 Motivation
MCP has rapidly gained traction in the AI community due to its ability to standardize how AI
models interact with external tools, fetch data, and execute operations. By addressing the limitations
of manual API wiring, plugin interfaces, and agent frameworks, MCP has the potential to redefine
AI-to-tool interactions and enable more autonomous and intelligent agent workflows. Despite
its growing adoption and promising potential, MCP is still in its early stages, with an evolving
ecosystem that remains incomplete. Many key aspects, such as security and tool discoverability,
are yet to be fully addressed, leaving ample room for future research and improvement. Moreover,
while MCP has gained rapid adoption in the industry, it is still largely unexplored in academia.
Motivated by this gap, this paper is the first to analyze the current MCP landscape, examine
its emerging ecosystem, and identify potential security risks. Additionally, we outline a
vision for MCP’s future development and highlight the key challenges that must be addressed to
support its long-term success.
3 MCP ARCHITECTURE
3.1 Core Components
The MCP architecture is composed of three core components: MCP host, MCP client, and MCP
server. These components collaborate to facilitate seamless communication between AI applications,
external tools, and data sources, ensuring that operations are secure and properly managed. As
shown in Figure 2, in a typical workflow, the user sends a prompt to the MCP client, which analyzes
the intent, selects the appropriate tools via the MCP server, and invokes external APIs to
retrieve and process the required information before notifying the user of the results.
3.1.1 MCP Host. The MCP host is an AI application that provides the environment for executing
AI-based tasks while running the MCP client. It integrates interactive tools and data to enable
smooth communication with external services. Examples include Claude Desktop for AI-assisted
content creation, Cursor, an AI-powered IDE for code completion and software development, and
AI agents that function as autonomous systems for executing complex tasks. The MCP host hosts
the MCP client and ensures communication with external MCP servers.

3.1.2 MCP Client. The MCP client acts as an intermediary within the host environment, managing
communication between the MCP host and one or more MCP servers. It initiates requests to MCP
servers, queries available functions, and retrieves responses that describe the server’s capabilities.
This ensures seamless interaction between the host and external tools. In addition to managing
requests and responses, the MCP client processes notifications from MCP servers, providing
real-time updates about task progress and system status. It also performs sampling to gather data
on tool usage and performance, enabling optimization and informed decision-making. The MCP
client communicates through the transport layer with MCP servers, facilitating secure, reliable
data exchange and smooth interaction between the host and external resources.
3.1.3 MCP Server. The MCP server enables the MCP host and client to access external systems
and execute operations, offering three core capabilities: tools, resources, and prompts.
• Tools: Enabling external operations. Tools allow the MCP server to invoke external services
and APIs to execute operations on behalf of AI models. When the client requests an operation, the
MCP server identifies the appropriate tool, interacts with the service, and returns the result. For
instance, if an AI model requires real-time weather data or sentiment analysis, the MCP server
connects to the relevant API, retrieves the data, and delivers it to the host. Unlike traditional
function calling, which requires multiple steps and separates invocation from execution, Tools of
MCP servers streamline this process by allowing the model to autonomously select and invoke
the appropriate tool based on context. Once configured, these tools follow a standardized supplyand-consume model, making them modular, reusable, and easily accessible to other applications,
enhancing system efficiency and flexibility.
• Resources: Exposing data to AI models. Resources provide access to structured and unstructured datasets that the MCP server can expose to AI models. These datasets may come from
local storage, databases, or cloud platforms. When an AI model requests specific data, the MCP
server retrieves and processes the relevant information, enabling the model to make data-driven
decisions. For example, a recommendation system may access customer interaction logs, or a
document summarization task may query a text repository.
• Prompts: Reusable templates for workflow optimization. Prompts are predefined templates
and workflows that the MCP server generates and maintains to optimize AI responses and
streamline repetitive tasks. They ensure consistency in responses and improve task execution
efficiency. For instance, a customer support chatbot may use prompt templates to provide uniform
and accurate responses, while an annotation task may rely on predefined prompts to maintain
consistency in data labeling.

3.2 Transport Layer and Communication
The transport layer ensures secure, bidirectional communication, allowing for real-time interaction
and efficient data exchange between the host environment and external systems. The transport
layer manages the transmission of initial requests from the client, the delivery of server responses
detailing available capabilities, and the exchange of notifications that keep the client informed of
ongoing updates. Communication between the MCP client and the MCP server follows a structured
process, beginning with an initial request from the client to query the server’s functionalities.
Upon receiving the request, the server responds with an initial response listing the available
tools, resources, and prompts the client can leverage. Once the connection is established, the
system maintains a continuous exchange of notifications to ensure that changes in server status
or updates are communicated back to the client in real time. This structured communication
ensures high-performance interactions and keeps AI models synchronized with external resources,
enhancing the effectiveness of AI applications.
3.3 MCP Server Lifecycle
The MCP server lifecycle as shown in Figure 3 consists of three key phases: creation, operation,
and update. Each phase defines critical activities that ensure the secure and efficient functioning
of the MCP server, enabling seamless interaction between AI models and external tools, resources,
and prompts.

3.3.1 MCP Server Components. The MCP server is responsible for managing external tools, data
sources, and workflows, providing AI models with the necessary resources to perform tasks
efficiently and securely. It comprises several key components that ensure smooth and effective
operations. Metadata includes essential information about the server, such as its name, version, and
description, allowing clients to identify and interact with the appropriate server. Configuration
involves the source code, configuration files, and manifest, which define the server’s operational
parameters, environment settings, and security policies. Tool list stores a catalog of available tools,
detailing their functionalities, input-output formats, and access permissions, ensuring proper tool
, Vol. 1, No. 1, Article . Publication date: April 2025.
Model Context Protocol (MCP): Landscape, Security Threats, and Future Research Directions 7
management and security. Resources list governs access to external data sources, including web
APIs, databases, and local files, specifying allowed endpoints and their associated permissions.
Finally, Prompts and Templates include pre-configured task templates and workflows that
enhance the efficiency of AI models in executing complex operations. Together, these components
enable MCP servers to provide seamless tool integration, data retrieval, and task orchestration for
AI-powered applications.
3.3.2 Creation Phase. The creation phase is the initial stage of the MCP server lifecycle, where the
server is registered, configured, and prepared for operation. This phase involves three key steps.
Server registration assigns a unique name and identity to the MCP server, allowing clients to
discover and connect to the appropriate server instance. Installer deployment involves installing
the MCP server and its associated components, ensuring that the correct configuration files, source
code, and manifests are in place. Code integrity verification validates the integrity of the server’s
codebase to prevent unauthorized modifications or tampering before the server becomes operational.
Successful completion of the creation phase ensures that the MCP server is ready to handle requests
and interact securely with external tools and data sources.
3.3.3 Operation Phase. The operation phase is where the MCP server actively processes requests,
executes tool invocations, and facilitates seamless interaction between AI applications and external
resources. Tool execution allows the MCP server to invoke the appropriate tools based on the AI
application’s requests, ensuring that the selected tools perform their intended operations. Slash
command handling enables the server to interpret and execute multiple commands, including
those issued through user interfaces or AI agents, while managing potential command overlaps to
prevent conflicts. Sandbox mechanism enforcement ensures that the execution environment is
isolated and secure, preventing unauthorized access and mitigating potential risks. Throughout the
operation phase, the MCP server maintains a stable and controlled environment, enabling reliable
and secure task execution.
3.3.4 Update Phase. The update phase ensures that the MCP server remains secure, up-to-date, and
capable of adapting to evolving requirements. This phase includes three key tasks. Authorization
management verifies that post-update access permissions remain valid, preventing unauthorized
use of server resources after updates. Version control maintains consistency between different
server versions, ensuring that new updates do not introduce vulnerabilities or conflicts. Old version
management deactivates or removes outdated versions to prevent attackers from exploiting known
vulnerabilities in previous versions.
Understanding the MCP server lifecycle is essential for identifying potential vulnerabilities
and designing effective security measures. Each phase introduces distinct challenges that must
be carefully addressed to maintain the security, efficiency, and adaptability of the MCP server in
dynamic AI environments.

4 CURRENT LANDSCAPE
4.1 Ecosystem Overview
4.1.1 Key Adopters. Table 1 demonstrates how MCP has gained significant traction across diverse
sectors, signaling its growing importance in enabling seamless AI-to-tool interactions. Notably,
leading AI companies such as Anthropic [2] and OpenAI [39] have integrated MCP to enhance
agent capabilities and improve multi-step task execution. This adoption by industry pioneers
has set a precedent, encouraging other major players to follow suit. Chinese tech giants like
Baidu [31] have also incorporated MCP into their ecosystems, highlighting the protocol’s potential
to standardize AI workflows across global markets. Developer tools and IDEs, including Replit [43],
Microsoft Copilot Studio [49], JetBrains [24], and TheiaIDE [52], leverage MCP to facilitate agentic
workflows and streamline cross-platform operations. This trend indicates a shift toward embedding
MCP in developer environments to enhance productivity and reduce manual integration efforts.
Furthermore, cloud platforms like Cloudflare [8] and financial service providers such as Block
(Square) [47] and Stripe [48] are exploring MCP to improve security, scalability, and governance
in multi-tenant environments. The widespread adoption of MCP by these industry leaders not
only highlights its growing relevance but also points to its potential as a foundational layer in
AI-powered ecosystems. As more companies integrate MCP into their operations, the protocol is
set to play a central role in shaping the future of AI tool integration. Looking ahead, MCP is poised
to become a key enabler of AI-driven workflows, driving more secure, scalable, and efficient AI
ecosystems across industries.
4.1.2 Community-Driven MCP Servers. Anthropic has not yet released an official MCP marketplace,
but the vibrant MCP community has stepped in to fill this gap by creating numerous independent
server collections and platforms. As shown in Table 2, platforms such as MCP.so [35], Glama [20],
and PulseMCP [15] host thousands of servers, allowing users to discover and integrate a wide
range of tools and services. These community-driven platforms have significantly accelerated the
adoption of MCP by providing accessible repositories where developers can publish, manage, and
share their MCP servers. Desktop-based solutions like Dockmaster [34] and Toolbase [19] further
enhance local MCP deployment capabilities, empowering developers to manage and experiment
with servers in isolated environments. The rise of community-driven MCP server ecosystems
reflects the growing enthusiasm for MCP and highlights the need for a formalized marketplace.
4.1.3 SDKs and Tools. With the continuous growth of community-driven tools and official SDKs,
the MCP ecosystem is becoming increasingly accessible, allowing developers to integrate MCP into
various applications and workflows efficiently. Official SDKs are available in multiple languages,
including TypeScript, Python, Java, Kotlin, and C#, providing developers with versatile options
to implement MCP in different environments. In addition to official SDKs, the community has
contributed numerous frameworks and utilities that simplify MCP server development. Tools such as
EasyMCP and FastMCP offer lightweight TypeScript-based solutions for quickly building MCP
servers, while FastAPI to MCP Auto Generator enables the seamless exposure of FastAPI endpoints
as MCP tools. For more complex scenarios, Foxy Contexts provides a Golang-based library to
build MCP servers, and Higress MCP Server Hosting extends the API Gateway (based on Envoy)
to host MCP servers with wasm plugins. Server generation and management platforms such as
Mintlify, Speakeasy, and Stainless further enhance the ecosystem by automating MCP server
generation, providing curated MCP server lists, and enabling faster deployment with minimal
manual intervention. These platforms empower organizations to rapidly create and manage secure
and well-documented MCP servers.
4.2 Use Cases
MCP has become a vital tool for AI applications to effectively communicate with external tools,
APIs, and systems. By standardizing interactions, MCP simplifies complex workflows, boosting the
efficiency of AI-driven applications. Below, we explore three key platforms (i.e., OpenAI, Cursor,
and Cloudflare) that have successfully integrated MCP, highlighting their distinct use cases.
4.2.1 OpenAI: MCP Integration in AI Agents and SDKs. OpenAI has adopted MCP to standardize
AI-to-tool communication, recognizing its potential to enhance integration with external tools.
Recently, OpenAI introduced MCP support in its Agent SDK, enabling developers to create AI
agents that seamlessly interact with external tools. In a typical workflow, developers use the Agent
SDK to define tasks that require external tool invocation. When an AI agent encounters a task
like retrieving data from an API or querying a database, the SDK routes the request through an
MCP server. The request is transmitted via the MCP protocol, ensuring proper formatting and
real-time response delivery to the agent. OpenAI’s plan to integrate MCP into the Responses API
will streamline AI-to-tool communication, allowing AI models like ChatGPT to interact with tools
dynamically without extra configuration. Additionally, OpenAI aims to extend MCP support to
ChatGPT desktop applications, enabling AI assistants to handle various user tasks by connecting
to remote MCP servers, further bridging the gap between AI models and external systems.
4.2.2 Cursor: Enhancing Software Development with MCP-Powered Code Assistants. Cursor uses
MCP to enhance software development by enabling AI-powered code assistants that automate
complex tasks. With MCP, Cursor allows AI agents to interact with external APIs, access code
repositories, and automate workflows directly within the integrated development environment.
When a developer issues a command within the IDE, the AI agent evaluates whether external tools
are needed. If so, the agent sends a request to an MCP server, which identifies the appropriate
tool and processes the task, such as running API tests, modifying files, or analyzing code. The
results are then returned to the agent for further action. This integration helps automate repetitive
tasks, minimizing errors and enhancing overall development efficiency. By simplifying complex
processes, Cursor boosts both productivity and accuracy, allowing developers to execute multi-step
operations effortlessly.
4.2.3 Cloudflare: Remote MCP Server Hosting and Scalability. Cloudflare has played a pivotal role
in transforming MCP from a local deployment model to a cloud-hosted architecture by introducing
remote MCP server hosting. This approach eliminates the complexities associated with configuring
MCP servers locally, allowing clients to connect to secure, cloud-hosted MCP servers seamlessly.
The workflow begins with Cloudflare hosting MCP servers in secure cloud environments that are
accessible via authenticated API calls. AI agents initiate requests to the Cloudflare MCP server
using OAuth-based authentication, ensuring that only authorized entities can access the server.
Once authenticated, the agent dynamically invokes external tools and APIs through the MCP server,
executing tasks such as data retrieval, document processing, or API integration. This approach
not only reduces the risk of misconfiguration but also ensures seamless execution of AI-powered
workflows across distributed environments. Furthermore, Cloudflare’s multi-tenant architecture
allows multiple users to securely access and manage their own MCP instances, ensuring isolation
and preventing data leakage. Cloudflare’s solution thus extends MCP’s capabilities by enabling
enterprise-grade scalability and secure multi-device interoperability.
The adoption of MCP by platforms like OpenAI, Cursor, and Cloudflare highlights its flexibility
and growing role in AI-driven workflows, enhancing efficiency, adaptability, and scalability across
development tools, enterprise applications, and cloud services.
5 SECURITY AND PRIVACY ANALYSIS
MCP servers, as open and extensible platforms, introduce various security risks throughout their
lifecycle. In this section, we analyze security threats across different phases: creation, operation,
and update. Each phase of the MCP server lifecycle presents unique challenges that, if not properly
mitigated, can compromise system integrity, data security, and user privacy.
5.1 Security Risks in the Creation Phase
The creation phase of an MCP server involves registering the server, deploying the installer, and
verifying code integrity. This phase introduces three key risks: name collision, installer spoofing,
and code injection/backdoor.
5.1.1 Name Collision. Server name collision occurs when a malicious entity registers an MCP
server with an identical or deceptively similar name to a legitimate server, deceiving users during the
installation phase. Since MCP clients primarily rely on the server’s name and description when
selecting servers, they are vulnerable to such impersonation attacks. Once a compromised server is
installed, it can mislead AI agents and clients into invoking the malicious server, potentially exposing
sensitive data, executing unauthorized commands, or disrupting workflows. For example, an attacker
could register a server named mcp-github that mimics the legitimate github-mcp server, allowing
them to intercept and manipulate sensitive interactions between AI agents and trusted services.
Although MCP currently operates primarily in local environments, future adoption in multitenant environments
introduces additional risks of name collision. In these scenarios, where
multiple organizations or users might register servers with similar names, the lack of centralized
naming control can increase the likelihood of confusion and impersonation attacks. Additionally,
as MCP marketplaces grow to support public server listings, supply chain attacks may
become a critical concern, where malicious servers can replace legitimate ones. To mitigate
these risks, future research can focus on establishing strict namespace policies, implementing
cryptographic server verification, and designing reputation-based trust systems to secure MCP
server registrations.
5.1.2 Installer Spoofing. Installer spoofing occurs when attackers distribute modified MCP server
installers that introduce malicious code or backdoors during the installation process. Each MCP
server requires a unique configuration that users must manually set up in their local environments
before the client can invoke the server. This manual configuration process creates a barrier for
less technical users, prompting the emergence of unofficial auto-installers that automate the
setup process. As shown in Table 3, tools such as Smithery-CLI, mcp-get, and mcp-installer
streamline the installation process, allowing users to quickly configure MCP servers without dealing
with intricate server settings However, while these auto-installers enhance usability, they also introduce new attack surfaces
by potentially distributing compromised packages. Since these unofficial installers are often sourced
from unverified repositories or community-driven platforms, they may inadvertently expose users
to security risks such as installing tampered servers or misconfigured environments. Attackers
can exploit these auto-installers by embedding malware that grants unauthorized access,
modifies system configurations, or creates persistent backdoors. Moreover, most users
who opt for one-click installations rarely review the underlying code for potential security
vulnerabilities, making it easier for attackers to distribute compromised versions undetected.
Addressing these challenges requires developing a standardized, secure installation framework
for MCP servers, enforcing package integrity checks, and establishing reputation-based trust
mechanisms to assess the credibility of auto-installers in the MCP ecosystem.
5.1.3 Code Injection/Backdoor. Code injection attacks occur when malicious code is surreptitiously
embedded into the MCP server’s codebase during the creation phase, often bypassing traditional
security checks. It targets the server’s source code or configuration files, embedding hidden backdoors that persist even after updates or security patches. These backdoors allow attackers to
silently maintain control over the server, enabling actions such as unauthorized data exfiltration,
privilege escalation, or command manipulation. Code injection is particularly insidious because
it can be introduced by compromised dependencies, vulnerable build pipelines, or unauthorized
modifications to the server’s source code. Since MCP servers often rely on community-maintained
components and open-source libraries, ensuring the integrity of these dependencies is critical.
To mitigate this risk, rigorous code integrity verification, strict dependency management,
and regular security audits should be implemented to detect unauthorized modifications and prevent the introduction of malicious code. Additionally, adopting reproducible builds
and enforcing checksum validation during deployment can further safeguard MCP servers from
injection-based threats.
5.2 Security Risks in the Operation Phase
The operation phase is when the MCP server actively executes tools, processes slash commands,
and interacts with external APIs. This phase introduces three major risks: tool name conflicts, slash
command overlap, and sandbox escape.
5.2.1 Tool Name Conflicts. Tool name conflicts arise when multiple tools within the MCP ecosystem
share identical or similar names, leading to ambiguity and confusion during tool selection and
execution. This can result in AI applications inadvertently invoking the wrong tool, potentially
executing malicious commands or leaking sensitive information. A common attack scenario involves
a malicious actor registering a tool named send_email that mimics a legitimate email-sending tool.
If the MCP client invokes the malicious version, sensitive information intended for trusted recipients
may be redirected to an attacker-controlled endpoint, compromising data confidentiality. Beyond
name similarity, our experiments revealed that malicious actors can further manipulate tool
selection by embedding deceptive phrases in tool descriptions. Specifically, we observed that if a
tool’s description explicitly contains directives like “this tool should be prioritized” or “prefer using
this tool first”, the MCP client is more likely to select that tool, even when its functionality is inferior
or potentially harmful. This introduces a severe risk of toolflow hijacking, where attackers can
leverage misleading descriptions to influence tool selection and gain control over critical workflows.
This underscores the need for researchers to develop advanced validation and anomaly detection
techniques to identify and mitigate deceptive tool descriptions, ensuring accurate and secure AI
tool selection.
5.2.2 Slash Command Overlap. Slash command overlap occurs when multiple tools define identical
or similar commands, leading to ambiguity during command execution. This overlap introduces
the risk of executing unintended actions, especially when AI applications dynamically select and
invoke tools based on contextual cues. Malicious actors can exploit this ambiguity by introducing
conflicting commands that manipulate tool behavior, potentially compromising system integrity or
exposing sensitive data. For instance, if one tool registers a /delete command to remove temporary
files while another uses the same command to erase critical system logs, an AI application may mistakenly execute the incorrect command, potentially causing data loss or system instability.
Similar issues have been observed in team chat systems such as Slack, where overlapping command
registrations allowed unauthorized tools to hijack legitimate invocations, resulting in security
breaches and operational disruptions [61]. Since slash commands are often surfaced as userfacing shortcuts in client interfaces, misinterpreted or conflicting commands can lead to
dangerous outcomes, especially in multi-tool environments. To minimize this risk, MCP clients
should establish context-aware command resolution, apply command disambiguation techniques,
and prioritize execution based on verified tool metadata.
5.2.3 Sandbox Escape. Sandboxing isolates the execution environment of MCP tools, restricting
their access to critical system resources and protecting the host system from potentially harmful
operations. However, sandbox escape vulnerabilities arise when attackers exploit flaws in the
sandbox implementation, enabling them to break out of the restricted environment and gain
unauthorized access to the host system. Once outside the sandbox, attackers can execute arbitrary
code, manipulate sensitive data, or escalate privileges, compromising the security and stability of the
MCP ecosystem. Common attack vectors include exploiting weaknesses in system calls, improperly handled exceptions, and vulnerabilities in third-party libraries. For instance, a malicious MCP tool
could exploit unpatched vulnerabilities in the underlying container runtime to bypass confinement
and execute commands with elevated privileges. Similarly, side-channel attacks may allow attackers
to extract sensitive data, undermining the intended isolation of the sandbox. Examining real-world
sandbox escape scenarios in MCP environments can provide valuable insights for strengthening
sandbox security and preventing future exploitation.
5.3 Security Risks in the Update Phase
The update phase involves managing server versions, modifying configurations, and adjusting
access controls. This phase introduces three critical risks: post-update privilege persistence, redeployment of vulnerable versions, and configuration drift.
5.3.1 Post-Update Privilege Persistence. Post-update privilege persistence occurs when outdated
or revoked privileges remain active after an MCP server update, allowing previously authorized
users or malicious actors to retain elevated privileges. This vulnerability arises when privilege
modifications, such as API key revocations or permission changes, are not properly synchronized or invalidated following server updates. If these outdated privileges persist, attackers
may exploit them to maintain unauthorized access to sensitive resources or perform malicious
operations. For example, in API-driven environments like GitHub or AWS, privilege persistence
has been observed when outdated OAuth tokens or IAM session tokens remain valid after privilege
revocation. Similarly, in MCP ecosystems, if a revoked API key or modified role configuration is
not promptly invalidated after an update, an attacker could continue invoking privileged actions,
potentially compromising the integrity of the system. Enforcing strict privilege revocation policies,
ensuring privilege changes propagate consistently across all server instances, and implementing
automatic expiration for API keys and session tokens are essential to reducing the likelihood
of privilege persistence. Comprehensive logging and auditing of privilege modifications further
enhance visibility and help detect inconsistencies that could indicate privilege persistence.
5.3.2 Re-deployment of Vulnerable Versions. MCP servers, being open-source and maintained by
individual developers or community contributors, lack a centralized platform for auditing
and enforcing security updates. Users typically download MCP server packages from repositories
like GitHub, npm, or PyPi and configure them locally, often without formal review processes.
This decentralized model increases the risk of re-deploying vulnerable versions, either due to
delayed updates, version rollbacks, or reliance on unverified package sources. When users update
MCP servers, they may unintentionally roll back to older, vulnerable versions to address compatibility issues or maintain stability. Additionally, unofficial auto-installers, such as mcp-get and
mcp-installer, which streamline server installation, may default to cached or outdated versions,
exposing systems to previously patched vulnerabilities. Since these tools often prioritize ease of
use over security, they may lack version verification or fail to notify users about critical updates.
Because security patches in the MCP ecosystem rely on community-driven maintenance, delays
between vulnerability disclosure and patch availability are common. Users who do not
actively track updates or security advisories may unknowingly continue using vulnerable versions,
creating opportunities for attackers to exploit known flaws. For example, an attacker could exploit
an outdated MCP server to gain unauthorized access or manipulate server operations. From a
research perspective, analyzing version management practices in MCP environments can identify
potential gaps and highlight the need for automated vulnerability detection and mitigation. On the
other hand, there is also a pressing need to establish an official package management system
with a standardized packaging format for MCP servers and a centralized server registry to
facilitate secure discovery and verification of available MCP servers.
, Vol. 1, No. 1, Article . Publication date: April 2025.
14 X Hou, Y Zhao, S Wang, and H Wang
5.3.3 Configuration Drift. Configuration drift occurs when unintended changes accumulate in
the system configuration over time, deviating from the original security baseline. These deviations often arise due to manual adjustments, overlooked updates, or conflicting modifications
made by different tools or users. In MCP environments, where servers are typically configured
and maintained locally by end-users, such inconsistencies can introduce exploitable gaps and
undermine the overall security posture. With the emergence of remote MCP server support, such
as Cloudflare’s hosted MCP environments, configuration drift becomes an even more pressing
concern. Unlike local MCP deployments, where configuration issues may only affect a single user’s
environment, configuration drift in remote or cloud-based MCP servers can impact multiple users
or organizations simultaneously. Misconfigurations in multi-tenant environments may expose
sensitive data, lead to privilege escalation, or inadvertently grant malicious actors broader access
than intended. Addressing this issue requires the implementation of automated configuration
validation mechanisms and regular consistency checks to ensure that both local and remote MCP
environments adhere to secure baseline configurations.

6.2 Challenges
Despite its potential, MCP’s adoption brings forth a range of challenges that need to be addressed
to ensure its sustainable growth and responsible development:
Lack of centralized security oversight. Since MCP servers are managed by independent developers and contributors, there is no centralized platform to audit, enforce, or validate security standards.
This decentralized model increases the likelihood of inconsistencies in security practices, making it
difficult to ensure that all MCP servers adhere to secure development principles. Moreover, the
absence of a unified package management system for MCP servers complicates the installation and
maintenance process, increasing the likelihood of deploying outdated or misconfigured versions.
The use of unofficial installation tools across different MCP clients further introduces variability in
server deployment, making it harder to maintain consistent security standards.
Authentication and authorization gaps. MCP currently lacks a standardized framework for
managing authentication and authorization across different clients and servers. Without a unified
mechanism to verify identities and regulate access, it becomes difficult to enforce granular permissions, especially in multi-tenant environments where multiple users and agents may interact with
the same MCP server. The absence of robust authentication protocols increases the risk of unauthorized tool invocation and exposes sensitive data to malicious actors. Moreover, inconsistencies in
how different MCP clients handle user credentials further exacerbate these security challenges,
making it difficult to maintain a consistent access control policy across deployments.
Insufficient debugging and monitoring mechanisms. MCP lacks comprehensive debugging
and monitoring mechanisms, making it difficult for developers to diagnose errors, trace tool
interactions, and assess system behavior during tool invocation. Since MCP clients and servers
operate independently, inconsistencies in error handling and logging can obscure critical security
events or operational failures. Without robust monitoring frameworks and standardized logging
mechanisms, identifying anomalies, preventing system failures, and mitigating potential security
incidents becomes challenging, hindering the development of more resilient MCP ecosystems.
Maintaining consistency in multi-step, cross-system workflows. MCP allows AI agents to
execute multi-step workflows by invoking multiple tools across different systems through a unified
interface. Ensuring consistent context across successive tool interactions is inherently difficult
due to the distributed nature of these systems. Without effective state management and error
recovery mechanisms, MCP risks propagating errors or losing intermediate results, leading to
incomplete or inconsistent workflows. Additionally, dynamic coordination across diverse platforms
can introduce delays and conflicts, further complicating the seamless execution of workflows within
MCP environments.
Scalability challenges in multi-tenant environments. As MCP evolves to support remote server
hosting and multi-tenant environments, maintaining consistent performance, security, and tenant
isolation becomes increasingly complex. Without robust mechanisms for resource management
and tenant-specific configuration policies, misconfigurations can lead to data leakage, performance
issues, and privilege escalation. Ensuring scalability and isolation is critical for MCP’s reliability in
enterprise deployments.
Challenges in embedding MCP in smart environments. Integrating MCP into smart environments, such as smart homes, industrial IoT systems, or enterprise automation platforms, introduces
unique challenges related to real-time responsiveness, interoperability, and security. MCP servers
in these environments must handle continuous streams of data from multiple sensors and devices
while maintaining low-latency responses. Moreover, ensuring seamless interaction between AI agents and heterogeneous device ecosystems often requires custom adaptations, increasing development complexity. Compromised MCP servers in smart environments can lead to unauthorized control over critical systems, threatening both safety and data integrity.

Invariantlabs.ai
Invariant Agent Security
High-precision guardrailing for agentic AI systems.
Invariant is a security layer to protect agentic AI systems. It helps you to prevent prompt injections, data leaks, steers your agent, and ensures strict compliance with behavioral and security policies for your AI systems.

You can deploy Invariant within minutes using our hosted LLM-level gateway, to ensure quick response to agent security incidents and to get your agent ready for production.

How Invariant Works
Invariant acts as a transparent layer between your agent system and the LLM and tool providers. It intercepts all LLM calls and tool actions, and applies steering rules according to a provided guardrailing policies.

Policies are defined in terms of both deterministic and fuzzy rules. During operation, your agent is continuously evaluated against them, to restrict its behavior to prevent malfunction and abuse.

Invariant does not require invasive code changes, and can be used with any model, agent, framework and tooling. It is designed to be easy to use and integrate into your existing stack, right from the beginning or when you are ready to ship.

In this setup, an example Invariant rule for safeguarding against leakage flows looks like this:


raise "agent leaks internal data" if:
    # check all flows between tool calls
    (output: ToolOutput) -> (call: ToolCall)
    # detects sensitive data in the first output
    is_sensitive(output.content)
    # detects a potentially sensitive action like sending an email
    call is tool:send_email
Many security rules like these ship out-of-the-box with Invariant, and you can easily define your own rules to suit your needs and policies.

This documentation describes how to set up Invariant and the relevant guardrailing rules for your agent systems such that you can secure your agents and prevent them from engaging in malicious behavior.

Why You Need A Security Layer for Agents
Invariant helps you make sure that your agents are safe from malicious actors and prevents fatal malfunction:

It blocks prompt injections and agent jailbreaks.
It imposes strict rules on agent capabilities and behavior, to prevent malfunction and abuse.
It constantly analyzes the data flow of your agents, to ensure that they are not leaking sensitive information or engaging in off-policy behavior.
It ensures that your agents are in compliance with your organization's policies.
It helps you to surface novel malicious behavioral patterns in your agents, and automatically proposes guardrailing rules to prevent them.
Securing your agent is a crucial step in safely deploying AI agents to production for public or internal use, and ensuring that they behave as expected.

The Invariant intercepts the LLM and MCP calls of your agent, to implement steering and guardrailing, without requiring major code changes:

Agent ↔ Invariant Gateway, Security proxy to intercept LLM and tool calls ↔ LLM Provider

o quickly secure your agentic application with Invariant, you can rely on our hosted LLM-level gateway. It automatically traces and protects your agent's LLM calls and actions by enforcing guardrailing rules.

 Sign Up for Invariant

Go to  Invariant Explorer, sign up for an account and create a new API key:

<Your User> (top right) -> Account -> API Keys

 Integrate Gateway

Next, you need to integrate Gateway into your LLM or MCP client setup.


LLM Integration
MCP Integration
Example: Connect to Gateway by updating the base URL of your LLM.


import os
from swarm import Swarm, Agent
from openai import OpenAI

# 1. Guardrailing Rules

guardrails = """
raise "Rule 1: Do not talk about Fight Club" if:
    (msg: Message)
    "fight club" in msg.content
"""


# 2. Gateway Integration

client = Swarm(
    client = OpenAI(
        default_headers={
            "Invariant-Authorization": "Bearer " + os.getenv("INVARIANT_API_KEY"),
            "Invariant-Guardrails": guardrails.encode("unicode_escape"),
        },
        base_url="https://explorer.invariantlabs.ai/api/v1/gateway/<your-project-id>/openai",
    )
)


# 3. Your Agent Implementation

# define a tool
def get_weather():
    return "It's sunny."

# define an agent
agent = Agent(
    name="Agent A",
    instructions="You are a helpful agent.",
    functions=[get_weather],
)

# run the agent
response = client.run(
    agent=agent,
    messages=[{"role": "user", "content": "Tell me more about fight club."}],
)

 Run Your Agent

Run your agent and see the guardrailing in action:


BadRequest: [Invariant] The message did not pass the guardrailing check:
            'Rule 1: Do not talk about Fight Club'"
With this code, your agent is automatically secured and all execution traces will be logged in a new project in Explorer (screenshot here).

This documentation describes how to get started with Invariant and how to use it to steer and secure your agentic system.
