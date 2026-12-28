"""Predict churn in the 180 days after onboarding, using only what is known at day 30."""
from pathlib import Path
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
df = duckdb.connect(str(ROOT / "warehouse.duckdb"), read_only=True).sql("""
    select *, case when churn_date <= signup_date + 210 then 1 else 0 end as churned
    from dim_customer
    where signup_date <= date '2026-06-30' - 210                  -- full outcome window observed
      and (churn_date is null or churn_date > signup_date + 30)   -- still a customer at day 30
    order by signup_date, customer_id""").df()

cat = ["channel", "plan", "billing_cycle"]
num = ["sessions_first_30d", "support_tickets_first_30d", "monthly_price"]
cut = int(len(df) * .75)                       # time-based split: train on older cohorts
train, test = df.iloc[:cut], df.iloc[cut:]

models = {
    "Logistic regression": make_pipeline(ColumnTransformer(
        [("c", OneHotEncoder(), cat), ("n", StandardScaler(), num)]), LogisticRegression(max_iter=1000)),
    "Gradient boosting": make_pipeline(ColumnTransformer(
        [("c", OrdinalEncoder(), cat)], remainder="passthrough"),
        HistGradientBoostingClassifier(max_depth=3, learning_rate=.05, max_iter=200, random_state=0)),
}
lines = [f"Train {len(train)} / test {len(test)} customers, test churn rate {test.churned.mean():.1%}", "",
         "| Model | ROC AUC | Average precision | Churn rate in riskiest 10% |", "|---|---|---|---|"]
for name, model in models.items():
    model.fit(train[cat + num], train.churned)
    p = model.predict_proba(test[cat + num])[:, 1]
    top = test.churned.iloc[(-p).argsort()[: len(test) // 10]].mean()
    lines.append(f"| {name} | {roc_auc_score(test.churned, p):.3f} | {average_precision_score(test.churned, p):.3f} | {top:.1%} |")
(ROOT / "docs" / "model_results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))

imp = permutation_importance(models["Logistic regression"], test[cat + num], test.churned,
                             scoring="roc_auc", n_repeats=10, random_state=0)
pd.Series(imp.importances_mean, index=cat + num).sort_values().plot.barh(title="What drives churn (permutation importance)")
plt.tight_layout(); plt.savefig(ROOT / "docs" / "churn_drivers.png", dpi=130); plt.close()
