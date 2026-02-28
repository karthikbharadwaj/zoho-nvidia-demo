"""
Customer History Store
━━━━━━━━━━━━━━━━━━━━━
Retrieves a customer's existing email threads so the LLM can generate
a context-aware response that references their complaint history.

Architecture:
  customer_id  ──►  CustomerHistoryStore.get_history()
                         │
                         ▼
                    past threads sorted by recency
                         │
                         ▼
                    top-K most relevant past messages
                    (filtered by same product / issue type)
                         │
                         ▼
                    injected into PromptBuilder as "prior_history"
"""

import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PastInteraction:
    thread_id: str
    product: str
    issue_category: str
    status: str          # resolved / open / escalated
    created_at: str
    resolved_at: Optional[str]
    csat_score: Optional[int]
    summary: str         # synthesised 1-line summary
    messages: list[dict] = field(default_factory=list)


class CustomerHistoryStore:
    """
    In-memory customer history loaded from the generated JSONL dataset.
    In production this would be a PostgreSQL / Zoho CRM API call.
    """

    def __init__(self, customers_jsonl: str = "data/synthetic/customers.jsonl"):
        self._store: dict[str, list[PastInteraction]] = {}
        if Path(customers_jsonl).exists():
            self._load(customers_jsonl)

    def _load(self, path: str):
        print(f"Loading customer history from {path} …")
        with open(path, encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                cid = rec["customer_id"]
                interactions = []
                for thread in rec.get("threads", []):
                    msgs = thread.get("messages", [])
                    # Build a 1-line summary from customer's first message
                    first_customer_msg = next(
                        (m["body"] for m in msgs if m["sender_type"] == "customer"), ""
                    )
                    summary = first_customer_msg[:120].strip()

                    interactions.append(PastInteraction(
                        thread_id=thread["thread_id"],
                        product=thread["product"],
                        issue_category=thread["issue_category"],
                        status=thread["status"],
                        created_at=thread["created_at"],
                        resolved_at=thread.get("resolved_at"),
                        csat_score=thread.get("csat_score"),
                        summary=summary,
                        messages=[
                            {"sender": m["sender_type"], "body": m["body"][:200]}
                            for m in msgs
                        ]
                    ))
                self._store[cid] = sorted(
                    interactions,
                    key=lambda x: x.created_at,
                    reverse=True   # most recent first
                )
        print(f"  Loaded history for {len(self._store):,} customers.")

    def get_history(self,
                    customer_id: str,
                    top_k: int = 3,
                    product_filter: str = None,
                    status_filter: str = None) -> list[PastInteraction]:
        """
        Returns the most recent past interactions for a customer.
        Optionally filtered by product or status.
        """
        threads = self._store.get(customer_id, [])
        if product_filter:
            threads = [t for t in threads if t.product == product_filter]
        if status_filter:
            threads = [t for t in threads if t.status == status_filter]
        return threads[:top_k]

    def format_history_block(self, interactions: list[PastInteraction]) -> str:
        """
        Format past interactions into a text block for prompt injection.
        Example:
          PRIOR HISTORY (3 past tickets):
          [2024-08-15] Zoho CRM | billing | RESOLVED (CSAT 4/5)
            Customer said: "मेरे खाते से ₹999 काटे गए..."
          ...
        """
        if not interactions:
            return "No prior history found for this customer."

        lines = [f"PRIOR HISTORY ({len(interactions)} past ticket(s)):"]
        for ix in interactions:
            resolved = "RESOLVED" if ix.resolved_at else ix.status.upper()
            csat_str = f" (CSAT {ix.csat_score}/5)" if ix.csat_score else ""
            date_str = ix.created_at[:10]
            lines.append(
                f"\n[{date_str}] {ix.product} | {ix.issue_category} | "
                f"{resolved}{csat_str}"
            )
            lines.append(f"  Issue summary: {ix.summary[:100]}…")

            # Include last exchange (customer + support) for richest context
            for msg in ix.messages[:2]:
                role = "Customer" if msg["sender"] == "customer" else "Support"
                lines.append(f"  {role}: {msg['body'][:150]}…")

        return "\n".join(lines)

    def add_customer(self, customer_id: str, threads: list):
        """For live inserts (e.g., after a new ticket is created)."""
        self._store[customer_id] = threads
