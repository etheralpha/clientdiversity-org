---
layout: markdown
title: Data Methodology
permalink: /methodology/
# redirect from the old path
redirect_from: /client-fingerprinting/

header: Data Methodology
subheader: 
---


There's no inherent way to know exactly what client a validator is running. Researchers use other metrics to make deductions on which client a validator is most likely operating. The problem is they cannot distinguish with 100% certainty which client a validator is running.


## Consensus Client Data

[EthPandaOps](https://lab.ethpandaops.io/ethereum/clients?t=7d) - Looks at the block proposals over the past week using graffiti watermarks. The marketshares are only for blocks that have a watermark listed (\~60-70%). Blocks that don't contain a watermark are ignored. Nimbus is underreported because they don't support watermarks.

[Miga Labs](https://migalabs.io/) - A crawler is used to count beacon nodes daily and their self-reported identity. However, this means that validators sharing a node are counted only once and nodes with fewer validators have a greater influence on the estimate. This method can also contain peering bias.

[ProbeLab](https://probelab.io/ethereum/charts/agent-types-avg/?chart_type=pie&max_agents=6) - A crawler is used to count beacon nodes daily and their self-reported identity. However, this means that validators sharing a node are counted only once and nodes with fewer validators have a greater influence on the estimate. This method can also contain peering bias.


## Execution Client Data

[Ethernodes](https://ethernodes.org/) - Methodology unknown.

[supermajority.info](https://supermajority.info) - Through social effort, supermajority.info (lead by Sonic) gathers **self-reported** client breakdown data and weighted against how many validators each entity has. This accounts for {{supermajority_geth}}% of the network. To estimate the remaining {{supermajority_other}}%, two steps were taken. The values that are "unknown" from the self-reported data are assumed to be 100% Geth. The remaining validators on the network are assumed to be 40% Geth, 40% Nethermind, and 20% split evenly among the other clients.
