# Project Synopsis

---

## 1. Title of the Project

**GraphSentinel: AI-Powered Fraud Investigation System**

---

## 2. Team Members

| S.No | Name               | USN          |
|------|--------------------|--------------|
| 1    | Ayman Dehalvi      | 2BU24AD020   |
| 2    | Hamdan Khan Pathan | 2BU24AD031   |
| 3    | Izhar Bagewadi     | 2BU24AD035   |
| 4    | Mohammed Asif      | 2BU25AD405   |

---

## 3. Problem Statement / Objective

Financial fraud is one of the most significant and growing challenges in the banking and digital payments ecosystem. Traditional rule-based fraud detection systems generate large volumes of false positives and fail to detect sophisticated, coordinated fraud patterns that span multiple accounts, devices, and geographic regions.

**The core problem:**
A machine learning model can flag a suspicious transaction, but it cannot explain why it is suspicious, who else might be involved, or what action should be taken — especially when fraud rings span multiple customers sharing device fingerprints, email domains, or billing regions.

**Objectives of this project:**

- Build an evidence-driven fraud investigation system that goes beyond a single model score to uncover connected fraud patterns using graph relationships.
- Leverage TigerGraph as a graph database to model and traverse relationships between Customers, Cards, Transactions, Devices, and Email Domains.
- Implement a bounded, agentic investigation pipeline that gathers structured evidence, records uncertainty, and proposes policy-compliant next actions.
- Provide a deterministic policy engine that routes investigative actions (e.g., Block Card, File SAR Report) to the appropriate human approval tier without allowing an LLM to execute banking actions autonomously.
- Build an analyst-facing UI that enables human oversight, evidence review, and case-based decision making.

---

## 4. Methodology / Technology to be Used

### 4.1 Architecture Overview

GraphSentinel follows a bounded state-machine investigation pipeline consisting of the following sequential stages:

1. **Trigger** — A flagged transaction ID is received as input to begin investigation.
2. **Graph Retrieval** — Installed GSQL queries are executed on TigerGraph to fetch transaction context, customer history, device neighbors, and prior cases.
3. **Evidence Ledger** — All retrieved facts are recorded as structured evidence items with source, query reference, and real entity IDs.
4. **Risk and Uncertainty Assessment** — Risk probability (suspiciousness) and evidence confidence (completeness) are computed as transparent heuristics.
5. **Deterministic Policy Engine** — Proposed actions are classified and routed:
   - Auto route for low-risk actions
   - L1 (human review) for transaction declines and card blocks up to $2,500
   - L2 (senior analyst) for large blocks, all-card blocks, and SAR filing
6. **Human Approval Gate** — Analyst reviews evidence, approves or rejects the proposed action.
7. **Case Writeback** — The complete investigation (case vertex, evidence vertices, entity links) is persisted back to TigerGraph and SQLite for future reference.

---

### 4.2 Technology Stack

| Category            | Technology / Tool                              | Purpose                                      |
|---------------------|------------------------------------------------|----------------------------------------------|
| Graph Database      | TigerGraph (Savanna / Community Edition)       | Core graph storage and traversal             |
| Query Language      | GSQL                                           | Bounded multi-hop graph queries              |
| Backend Framework   | Python 3.11+, FastAPI                          | Investigation engine and REST API            |
| AI / LLM (Optional) | OpenAI GPT                                     | Cited evidence summarization only            |
| Offline Index       | DuckDB                                         | Local CSV-based reproducible benchmark       |
| Case Persistence    | SQLite                                         | Investigation case history and progression   |
| Data Validation     | Pydantic                                       | Input models and contract enforcement        |
| Frontend / UI       | HTML, CSS, JavaScript                          | Analyst investigation dashboard              |
| Containerization    | Docker                                         | Portable deployment environment              |
| Deployment          | Render.com, GitHub Pages                       | Cloud hosting and benchmark preview          |
| Testing             | pytest                                         | Contract, policy, and API test suite         |

---

### 4.3 Graph Schema and Relationships

#### Vertex Types

| Vertex Type          | Description                                          |
|----------------------|------------------------------------------------------|
| Customer             | Bank customer with identity attributes               |
| Card                 | Payment card owned by a customer                     |
| Transaction          | Financial transaction record                         |
| DeviceProfile        | Stable hash of device fingerprint attributes         |
| EmailDomain          | Email domain used in a transaction                   |
| BillingRegion        | Geographic billing region of a transaction           |
| ClosedCase           | Historical closed fraud case from past records       |
| InvestigationCase    | Active or completed investigation case               |
| CaseEvidence         | Structured evidence item linked to an investigation  |

#### Edge Types (Relationships)

| Edge                | From               | To                 | Meaning                                          |
|---------------------|--------------------|--------------------|--------------------------------------------------|
| OWNS                | Customer           | Card               | Customer owns a payment card                     |
| MADE                | Customer           | Transaction        | Customer made a transaction                      |
| CARD_TX             | Card               | Transaction        | Card was used in a transaction (explicit only)   |
| FROM_DEVICE         | Transaction        | DeviceProfile      | Transaction originated from a device             |
| PURCHASER_EMAIL     | Transaction        | EmailDomain        | Purchaser email domain used in transaction       |
| RECIPIENT_EMAIL     | Transaction        | EmailDomain        | Recipient email domain used in transaction       |
| BILLED_IN           | Transaction        | BillingRegion      | Transaction billed in a geographic region        |
| CLOSED_CUSTOMER     | ClosedCase         | Customer           | Closed case linked to a customer                 |
| CLOSED_CARD         | ClosedCase         | Card               | Closed case linked to a card                     |
| CLOSED_TX           | ClosedCase         | Transaction        | Closed case linked to a transaction              |
| CASE_TX             | InvestigationCase  | Transaction        | Investigation triggered by a transaction         |
| CASE_EVIDENCE       | InvestigationCase  | CaseEvidence       | Evidence item recorded for an investigation      |

---

### 4.4 Investigation State Machine

The investigation follows a structured sequence of states:

| Step | State               | Description                                                            |
|------|---------------------|------------------------------------------------------------------------|
| 1    | Trigger             | Receive flagged transaction ID                                          |
| 2    | TransactionContext  | Fetch customer, device profile, and peer transactions                  |
| 3    | CustomerWindow      | Retrieve velocity, amount patterns, and regional baseline              |
| 4    | ProfileNeighbors    | Identify customers sharing the same device fingerprint                 |
| 5    | CaseMemory          | Retrieve prior closed cases for the customer or card                   |
| 6    | PatternEvidence     | Aggregate fraud motifs — velocity, shared device, cross-region         |
| 7    | RiskAndConfidence   | Compute risk probability and evidence confidence heuristics            |
| 8    | EvidenceRequest     | Request external confirmation when confidence is insufficient          |
| 9    | Reassessment        | Update risk and action proposal after new evidence arrives             |
| 10   | PolicyGate          | Route action to auto, L1 (human), or L2 (senior analyst)              |
| 11   | CaseWrite           | Persist investigation case, evidence, and entity links to graph and DB |

---

### 4.5 Installed GSQL Queries

Five bounded graph traversal queries are installed on TigerGraph to power the investigation:

| Query Name               | Graph Operation                                      | Purpose                                              |
|--------------------------|------------------------------------------------------|------------------------------------------------------|
| hh_transaction_context   | Transaction → Customer → prior transactions          | Separates isolated alerts from neighborhood evidence |
|                          | Transaction → DeviceProfile → peer transactions      |                                                      |
| hh_customer_window       | Customer → transactions within time bounds           | Detects velocity, amount repetition, region baseline |
| hh_profile_neighbors     | DeviceProfile → transactions → customer groups       | Identifies shared-origin motifs and fraud rings      |
| hh_prior_cases           | Customer → closed cases and written investigations   | Retrieves historical outcomes before current trigger |
| hh_case_transactions     | ClosedCase → involved transactions                   | Makes historical case evidence inspectable           |

---

### 4.6 Dataset

| Attribute       | Details                                               |
|-----------------|-------------------------------------------------------|
| Source          | HHGOA IEEE Dataset                                    |
| Transactions    | 590,742 transaction records                           |
| Identity Rows   | 144,432 customer identity records                     |
| Closed Cases    | 5,565 historical closed fraud cases                   |
| Benchmark Cases | 20 trigger cases (HHG-001 to HHG-020)                 |

---

### 4.7 Key Design Principles

- **No hallucinated graph edges** — The LLM cannot invent relationships; all graph edges come from verified source data only.
- **Evidence-first decisions** — Every action proposed is backed by cited entity IDs and specific query references.
- **Human-in-the-loop** — All high-risk actions require explicit analyst approval before any execution.
- **Reproducibility** — All 20 benchmark answers are fully reproducible from the supplied CSV dataset.
- **Transparency** — Risk scores and confidence values are clearly labeled as heuristics, not statistically calibrated ground truth.
