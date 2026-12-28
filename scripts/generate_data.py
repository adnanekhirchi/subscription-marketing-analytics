"""Generate a synthetic subscription business (customers, subscriptions, usage, ad spend)."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = Path(__file__).resolve().parents[1] / "data"
START, END = pd.Timestamp("2024-01-01"), pd.Timestamp("2026-06-30")
# channel: (share, cost per acquired customer, churn effect)
CHANNELS = {"google_ads": (.30, 55, .00), "meta_ads": (.25, 42, .35), "linkedin_ads": (.08, 130, -.25),
            "organic": (.25, 0, -.30), "referral": (.12, 40, -.50)}
PLANS = {"basic": (.55, 12), "pro": (.33, 29), "business": (.12, 79)}

n = 12000
channel = rng.choice(list(CHANNELS), n, p=[v[0] for v in CHANNELS.values()])
plan = rng.choice(list(PLANS), n, p=[v[0] for v in PLANS.values()])
annual = rng.random(n) < .22
signup = START + pd.to_timedelta(rng.integers(0, (END - START).days, n), unit="D")
engagement = rng.gamma(2.0, 4.0, n)                      # typical sessions in the first 30 days
sessions = rng.poisson(engagement)
tickets = rng.poisson(.5, n)

# monthly churn hazard depends on usage, support friction, billing cycle and channel
logit = (-2.6 - .11 * (sessions - 8) + .35 * tickets - 1.1 * annual
         + np.array([CHANNELS[c][2] for c in channel]))
hazard = 1 / (1 + np.exp(-logit))
lifetime = np.ceil(rng.exponential(30 / hazard)).astype(int)
churn = signup + pd.to_timedelta(lifetime, unit="D")
churn = pd.Series(churn).where(churn <= END)

ids = np.arange(1, n + 1)
pd.DataFrame({"customer_id": ids, "signup_date": signup, "channel": channel}).to_csv(OUT / "raw_customers.csv", index=False)
pd.DataFrame({"customer_id": ids, "plan": plan, "billing_cycle": np.where(annual, "annual", "monthly"),
              "monthly_price": [PLANS[p][1] for p in plan], "start_date": signup,
              "churn_date": churn}).to_csv(OUT / "raw_subscriptions.csv", index=False)
pd.DataFrame({"customer_id": ids, "sessions_first_30d": sessions,
              "support_tickets_first_30d": tickets}).to_csv(OUT / "raw_onboarding_usage.csv", index=False)

spend = []
acq = pd.DataFrame({"month": pd.Series(signup).dt.to_period("M").dt.to_timestamp(), "channel": channel})
for (month, ch), count in acq.value_counts().sort_index().items():
    cpa = CHANNELS[ch][1]
    if cpa:
        spend.append((month, ch, round(count * cpa * rng.uniform(.8, 1.25), 2)))
pd.DataFrame(spend, columns=["month", "channel", "spend_eur"]).to_csv(OUT / "raw_ad_spend.csv", index=False)
print(f"{n} customers, {churn.notna().mean():.0%} churned by {END.date()}")
