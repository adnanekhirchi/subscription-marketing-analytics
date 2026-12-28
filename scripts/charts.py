from pathlib import Path
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
db = duckdb.connect(str(ROOT / "warehouse.duckdb"), read_only=True)
def save(name):
    plt.tight_layout(); plt.savefig(ROOT / "docs" / name, dpi=130); plt.close()

db.sql("select month, mrr_eur from fct_mrr_monthly order by month").df().plot(x="month", y="mrr_eur", legend=False, title="Monthly recurring revenue (EUR)"); save("mrr.png")
db.sql("""select month_number, sum(retained)/sum(customers) as retention from fct_cohort_retention
          group by 1 order by 1""").df().plot(x="month_number", y="retention", legend=False, ylim=(0, 1), title="Retention by months since signup"); save("retention.png")
db.sql("select channel, ltv_to_cac from fct_channel_performance where spend_eur > 0 order by 2").df().plot.barh(x="channel", y="ltv_to_cac", legend=False, title="LTV : CAC by paid channel"); save("ltv_cac.png")
print(db.sql("select channel, customers, round(cac_eur,1) cac, round(monthly_churn_rate,3) churn, round(ltv_eur) ltv, round(ltv_to_cac,1) ratio from fct_channel_performance order by ratio desc nulls last").df().to_string(index=False))
