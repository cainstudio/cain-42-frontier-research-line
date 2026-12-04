# CAIN-42 Canonical Intelligence-State Manifest (Pre-E480 Forensic Audit)

- **Legal Entity:** FIRME AI CORPORATION
- **Official Identity:** CAIN-42 AGI–RSI superorganism
- **Mandatory Truth Statuses:** `AGI: NOT ESTABLISHED` · `RSI: EXPERIMENTAL` · `EXTERNAL INDEPENDENT REVIEW: NOT COMPLETED`
- **Audit Timestamp:** `2026-11-29T13:42:04Z`
- **Canonical Repo / Branch / HEAD:** `/root/cain-studio-platform` · `evolution-79` · `df5cde05c` (`df5cde05ce57bb7795576ed3ee588899224421d5`)
- **Highest Numbered Evolution (Pre-Mission):** `E479` (`e479-cdx-capability-dominance-2026-11-29`)
- **Latest Sealed Bundle:** `cic2-gate-calibration-2026-11-29` (`OMEGA-000000923`, `ALLOWED`)
- **Total OMEGA Seals in Registry:** `490`
- **Latest Externally Reproduced Evolution:** `NONE` (`EXTERNAL INDEPENDENT REVIEW: NOT COMPLETED`)
- **Assigned Mission Evolution ID:** `E480-GENESIS`
- **Three-Site Reconciliation:** `RECONCILED` (single-host caveat applies)
- **Frontier Release Gate:** `NO_GO` (blockers: `critical tests ran and none failed, artifacts signed, public claims map to evidence, working tree clean`)
- **Active CAIN Daemons:** `19` running systemd units

## Capability Classification Matrix (Pre-E480)

| Subsystem | Classification | Evidence | Key Limitation |
|---|---|---|---|
| Governance Core (OMEGA SEAL + MCPGate + JIT Tokens) | **VERIFIED** | 489 OMEGA seals in INDEX.json; single-use WAL ledger, Ed25519 signatures, JIT replay/expiry/revocation tests passing. | Local host signing key (not hardware HSM); no external administrative domain. |
| Memory Core (Ed25519 Hash-Chained Persistent SQLite WAL) | **VERIFIED** | Hash-chained Ed25519 SQLite stores verified across process restarts in MFO (885) and CIC-1 (922). | Fragmented across 6+ separate study-specific stores prior to E480 unification. |
| World Model Core (Bayesian Causal DAG + Interventional Prediction) | **EXPERIMENTAL** | MFO Engine 1 implemented; CLW (887) showed closed-loop experience->capability H2/H3 NOT_SUPPORTED. | Disconnected from capability inheritance and competing lineages prior to E480. |
| Capability Discovery & Inheritance Compiler | **EXPERIMENTAL** | CIC-1 (922) achieved 8/9 gates, H1/H3/H4/H5/H6/H7/H9/H10 true, but H2 failed on salt B. | Point-estimate admission bar caused false rejection on salt B; no multi-lineage dependency DAG. |
| Capability Composition Engine | **EXPERIMENTAL** | CIC-1 residual composition gained +0.35 on F3; OEC/OEC-2 NOT_SUPPORTED due to grammar coverage. | Prior studies lacked systematic comparison against naive composition and matched-compute controls in a unified lineage loop. |
| Competing Cognitive Lineages (Population Diversity & Recombination) | **IMPLEMENTED** | QD archive in MFO Engine 4 and racing_organism exist separately. | NOT integrated with persistent capability inheritance, composition, or meta-RSI prior to E480. |
| Level-1 / Level-2 / Level-3 Recursive Self-Improvement (Meta-RSI) | **EXPERIMENTAL** | Level-1 and narrow Level-2 probe-ordering gains observed (CIC-1 H7); Level-3 meta-RSI NOT_DEMONSTRATED (CIC-1 H8). | No multi-generation compounding of the research-improvement process established yet. |
| Collective Intelligence Core (Byzantine Fault-Tolerant Cognition) | **EXPERIMENTAL** | E356 supports governed collective correctness under Byzantine error; SMR/E404M/E405M failed general cognitive superiority. | Governed correctness != general cognitive superiority over best individual or equal-compute baseline. |
| Unified Cognitive Operating System & Continuity Scheduler | **IMPLEMENTED** | Separate loop prototypes exist (MFO, OLC, OSCH, CIC-1) without one unified state model or operational activation bridge. | Primary architectural gap targeted by E480-GENESIS. |
| External Independent Verification & Multi-Host Independence | **BLOCKED** | Standalone zero-import offline verifiers exist for bundles, but zero external third-party reviewers have executed and attested them. | Requires external human/organization execution; cannot be fabricated internally. |

## Historical RSI Plateaus, Negative Transfer, and Failures

Out of **383** recorded RSI claims in `platform-gateway/frontend/rsi-claims.json`, **85** are explicitly `NOT_SUPPORTED` and **39** are `PARTIAL`.

| Study | Verdict | Failure/Limit Mode | Forensic Finding |
|---|---|---|---|
| OEC / OEC-2 | `NOT_SUPPORTED` | composition_ceiling | Open-ended composition failed to improve because grammar coverage was the binding constraint (later confirmed by COV-1, OMEGA-000000911). |
| FDY (Open-World Foundry) | `NOT_SUPPORTED` | transfer_and_second_order_rsi_failure | H2 first-order transfer, H4 second-order RSI, and H5 equal-resource control all failed. |
| CLW (Closed-Loop World Model) | `NOT_SUPPORTED` | experience_to_capability_gap | H2 (experience improves capability) and H3 (improved mechanism selects better) both failed on both salts. |
| SMR / E404-M / E405-M / E405-Z | `NOT_SUPPORTED` | historical_rsi_plateau_and_drift | Shared-memory multi-agent RSI plateaued or drifted across 5-6 generations against isolated/matched controls. |
| XFR (E458 Abstraction Transfer) | `ABSTRACTION_TRANSFER_PARTIAL` | negative_transfer | Identity transfer caused negative transfer when agents and task representations were relabelled. |
| CGA (Curriculum Admission) | `NOT_SUPPORTED` | weak_verification_forgery | A 1-point admission check admitted 21/21 near-miss forgeries and solved 0/2 of 24 sealed tasks. |
| OLC-5 / OLC-6 / OLC-7 | `CORPUS_SATURATION_AND_FLOOR` | constructed_domain_and_benchmark_ceiling | 31/32 sklearn tabular tasks had base_dev >= 0.85 (ceiling saturation), while 16-feature XOR at 48 rows collapsed to chance (floor). |
| CIC-1 (Cognitive Inheritance) | `NOT_SUPPORTED` | inheritance_gate_miss_and_no_meta_rsi | Passed 8/9 gates, failed H2_INHERITANCE on salt B (dev gain 0.0417 < 0.05 point bar), and meta-RSI was NOT_DEMONSTRATED (non-inferior only). |
| ALL_489_SEALED_STUDIES | `EXTERNAL_REVIEW_NOT_COMPLETED` | missing_external_review_and_same_team_dependency | Zero external independent replications completed; all three websites are hosted on one VPS; all studies are same-team evaluated. |

## Forensic Diagnosis

CAIN-42 possesses strong cryptographic governance (OMEGA SEAL, MCPGate, JIT tokens, Ed25519 WAL memory) and 13+ separate experimental cognitive packages, but lacked ONE unified persistent cognitive operating system connecting calibrated capability inheritance, controlled capability composition, competing cognitive lineages, causal world modeling, collective intelligence benchmarking, multi-generation Level-2/Level-3 RSI testing, operational activation, and adversarial self-falsification under one state model.
