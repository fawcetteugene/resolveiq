from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Article:
    source_id: str
    title: str
    text: str
    tags: tuple[str, ...]


ARTICLES = [
    Article("KB-ORD-001", "Order status and order numbers", "Order numbers use the format ORD-####. A customer can view status from Orders > Order details. If a message contains an order number that does not match the order shown in the account, support must ask the customer to confirm the exact order number and should not infer ownership.", ("order", "status", "number")),
    Article("KB-PAY-001", "Duplicate payment review", "A duplicate payment report requires two transaction references or a bank statement excerpt with sensitive numbers redacted. Support may explain that the payment team will compare authorization and capture records, but must not promise a refund or claim that a refund was completed.", ("payment", "duplicate", "refund")),
    Article("KB-PAY-002", "Failed payment evidence", "For a failed payment, collect the displayed error, timestamp, currency, and whether the bank shows a pending or completed charge. Never ask for a full card number, CVV, password, or one-time password.", ("payment", "failed", "evidence")),
    Article("KB-HOT-001", "Overlapping hotel reservations", "Reservations for the same room cannot overlap. Ask for reservation IDs and check-in/check-out dates. Do not cancel, modify, or claim a reservation change without human approval.", ("hotel", "reservation", "overlap")),
    Article("KB-INV-001", "Inventory discrepancy", "Inventory counts refresh every 15 minutes. A discrepancy needs SKU, location, observed count, expected count, and time observed. A support agent may recommend a recount after the refresh window; only an approved operations user can adjust stock.", ("inventory", "sku", "count")),
    Article("KB-ACC-001", "Access and permissions", "Workspace access follows role permissions. Ask for workspace ID, user email domain, requested action, and the exact authorization error. Never grant access, alter roles, or request a password in chat.", ("access", "permission", "role")),
    Article("KB-CON-001", "Known configuration error", "If the checkout tax region is blank, an administrator can select a supported region under Settings > Tax. The change requires an approved administrator. Support can guide the user to the setting but cannot change it.", ("configuration", "tax", "settings")),
    Article("KB-RET-001", "Returns policy", "Demo orders are eligible for return within 30 days of delivery when the order is not marked final sale. This article is a fictional demo rule and does not authorize a return or refund action.", ("return", "order", "policy")),
]


def search(query: str, limit: int = 4) -> list[Article]:
    tokens = set(re.findall(r"[a-z0-9]+", query.lower()))
    scored = []
    for article in ARTICLES:
        haystack = f"{article.title} {article.text} {' '.join(article.tags)}".lower()
        score = sum(1 for token in tokens if token in haystack)
        if score:
            scored.append((score, article))
    return [article for _, article in sorted(scored, key=lambda x: x[0], reverse=True)[:limit]]

