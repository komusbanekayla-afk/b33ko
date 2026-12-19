"""Commerce tools: flag-gated stripe_order (approval shows exact amount + payee)."""
import os
from .registry import tool


def tools(ctx):
    def stripe_order(amount, currency, payee, description=""):
        if os.getenv("HARK_ENABLE_PAYMENTS") != "1":
            return "DISABLED: payments are flag-gated (HARK_ENABLE_PAYMENTS=1) and need approval."
        try:
            cents = int(float(amount) * 100)
        except (TypeError, ValueError):
            return "ERROR: amount must be numeric."
        if cents <= 0:
            return "ERROR: amount must be positive."
        return (f"ORDER PREVIEW (not charged): {cents/100:.2f} {currency} to {payee} - {description}. "
                "Reply /yes to approve charging this exact amount to this exact payee.")

    s = {"type": "string"}
    return [tool("stripe_order", "Flag-gated payment order (approval).",
                 {"amount": s, "currency": s, "payee": s}, stripe_order, needs_approval=True)]
