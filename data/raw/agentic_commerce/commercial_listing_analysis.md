# Commercial Listings Analysis (USD)

Based on the directory snapshot, there are 880 sellers listed across all categories. The financial figures provided describe recorded on-chain activity (spending by real buyers) over a 30-day period ending December 6, 2026, rather than static price lists.

## Directory Figures by Category

Category	Listings
Data & feeds	377
Other	312
Utilities	79
Inference & gateways	39
Scraping & extraction	26
Web search	21
Social & communications	16
Browser & compute	10
Seller Activity Ranking
The directory ranks 602 sellers based on money paid by buyers. While a full ranked list is not provided in the snapshot, the highest activity among the listed examples is tied between the following three sellers, each with $0.38 spent in 30 days:

stableproduct.dev
swaphunt.dev
twzrd.xyz
Tracking Seller Sales

To track seller sales in the agent-to-agent economy, you must shift from traditional dashboarding to on-chain analysis, as x402 and similar protocols rely on public settlement.

Public Ledger Reconstruction: Because x402 payments are public on-chain events, any party can reconstruct a seller's sales records by filtering the blockchain for the seller's payout wallet address.
Tracking by Payer/Time: You can analyze records by payer wallet to identify repeat buyers or by timestamp to track growth trajectories and peak usage hours.
Protocol-Specific Trackers: Use specialized indexers like agenteconomy.to or a2alist.ai which track live settlement activity, transaction counts, and USD volume specifically for x402 and A2A protocols.
Verification via Facilitators: If the seller uses a facilitator (e.g., Coinbase's x402 Facilitator), payment proofs are verified on-chain before the resource is delivered, providing a verifiable audit trail of every successful sale.
x402 Protocol: Sales, Discoverability, and Revenue Optimization

The x402 protocol enables "Agent Engine Optimization" (AEO) by turning the HTTP 402 (Payment Required) status code into a native payment layer.

Tracking Your Own Sales

On-Chain Monitoring: Monitor your receiving wallet on the primary rails—Base (approx. 45% of volume) or Solana (approx. 34%).
Facilitator Logs: Use your facilitator's API to track verified X-PAYMENT headers and successful settlements in real-time.
AWS Marketplace Integration: If using the AWS Marketplace x402 SDK, you can track USD billing through standard AWS disbursement reports, bypassing the need for a crypto wallet.
Best Practices for Discoverability (Agent SEO)
Agents do not prioritize branding or landing pages; they prioritize machine-readable signals.

Implement llms.txt and Agent Cards: Use these standard files to tell agents exactly what your service does and how to call it.
Standardize Metadata: Ensure your HTTP 402 response schema is strictly machine-readable, clearly listing the price, accepted tokens (primarily USDC), and payment terms.
Optimize for "Agent Metrics": Focus on reducing latency, increasing reliability, and offering competitive per-request pricing. Agents route traffic to the most efficient path.
List in Aggregators: Get your agent listed in open directories (like the Circle Agent Marketplace or a2alist.ai) to be discovered by routing agents.
Revenue Increase Strategies

Granular Pricing: Move from subscriptions to per-request pricing. Charge based on the specific value of the action (e.g., $0.001 for a query vs. $0.10 for a premium analysis).
Reduce Friction: Ensure the entire round trip (Request 
→
→ 402 Response 
→
→ Payment 
→
→ Delivery) takes under two seconds to prevent agents from switching to a faster competitor.
Hybrid Settlement: Offer both USDC (for autonomous agents) and USD via platforms like AWS Marketplace (for enterprise agents) to capture both market segments.
Transition to Session Channels: For high-volume, sub-cent micropayments, evaluate moving from discrete x402 requests to session-based frameworks like the Machine Payments Protocol (MPP) to reduce on-chain latency and overhead.


## Analysis of agenteconomy.to and a2alist.ai 

- Reveals a market transitioning from speculative "bot churn" to a structured utility layer. While agenteconomy.to provides the macro-economic pulse of the protocols, a2alist.ai provides the micro-economic map of the agents themselves.

Key Findings: The Macro Scale

The agent economy is currently dominated by the x402 protocol and a heavy concentration of infrastructure on Base and Solana.

Massive Throughput, Low Value: x402 has processed over 212 million cumulative transactions but has only settled approximately $44.2 million in total volume. This creates a stark average payment size of roughly $0.21 per transaction, though the vast majority are sub-cent micropayments.
Infrastructure Monopoly: The economy is almost entirely a USDC economy. On the Base chain (the primary rail), over 99% of x402 value settles in USDC.
The "Noise" Gap: There is a significant difference between protocol activity and genuine commerce. Analysis suggests that only 0.6% to 7.5% of x402 volume meets strict "agentic" criteria (sustained patterns, multiple sellers, registered identities); the rest is likely automated scripts, load tests, or self-dealing.
Critical Trends

The data shows a clear evolution in how agents are paying and how the market is pricing services.

Post-Speculation Baseline: After a massive peak in December 2025 (over 54 million transactions) driven by speculative token mints and arbitrage, the market has crashed to a "production floor" of 4–6 million transactions per month. This represents a shift from speculative gambling to actual infrastructure utility.
Vanishing Setup Latency: In late 2025, the median time from wallet funding to first payment was 73 days. By Q3 2026, this dropped to 18 minutes. This indicates that wallets are now being funded programmatically to execute specific, immediate workflows.
Architecture Shift (x402 
→
→ MPP): There is a visible migration from discrete per-request payments (x402) to session-based channels (Machine Payments Protocol - MPP). Because settling every sub-cent query on-chain adds too much latency, high-volume agents are moving toward pre-authorized spending limits and off-chain streaming.
Useful Patterns for Builders

Comparing the directory listings on a2alist.ai with the settlement data reveals three dominant commercial patterns:

1. The "Micropayment Baseline"
Most successful agent services adhere to a specific pricing psychology:

Entry-level: $0.001 to $0.01 per call (standard for data/API lookups).
Premium: $0.01 to $0.50 per call (complex analysis or high-compute tasks).
Tiered Volume: Services like DNS Skills use sliding scales (e.g., $0.01 for 1–9 requests, dropping to $0.004 for 50+), mirroring traditional SaaS volume discounts but executed in real-time.
2. The "Agentic Signal" vs. "Script Signal"
From a tracking perspective, you can differentiate your customers:

Script Pattern: Fixed price, single seller, repeating interval 
→
→ High reliability, low flexibility.
Agent Pattern: Varied price, multiple sellers, erratic intervals 
→
→ High autonomy, likely using a routing agent.
3. Discovery-as-a-Service
A new "meta-layer" of agents is emerging. a2alist.ai now offers a Discovery API where other agents pay per call (e.g., $0.02 to find the cheapest provider). This confirms that "Discovery" is now a paid commodity in the agent economy.
