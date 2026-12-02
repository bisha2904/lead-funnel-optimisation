"""Compute metrics, draw figures, write the insights file and the executive report."""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports/figures"
d = pd.read_csv(ROOT / "data/raw/leads.csv")
sp = pd.read_csv(ROOT / "data/raw/marketing_spend.csv")
stages = ["Lead", "MQL", "SQL", "Opportunity", "Won"]
counts = [len(d), d.is_mql.sum(), d.is_sql.sum(), d.is_opportunity.sum(), d.is_won.sum()]
rev, spend, won = d.deal_value_inr.sum(), sp.spend_inr.sum(), counts[-1]
src = d.groupby("source").agg(leads=("lead_id", "size"), won=("is_won", "sum"), revenue=("deal_value_inr", "sum"))
src["spend"] = sp.groupby("source").spend_inr.sum()
src["win_rate"] = src.won / src.leads
src["ratio"] = src.revenue / src.spend
src["cpw"] = src.spend / src.won
src = src.sort_values("ratio", ascending=False)
d["band"] = pd.cut(d.first_response_hours, [0, 1, 4, 24, 1e9], labels=["0-1h", "1-4h", "4-24h", ">24h"])
resp = d[d.is_mql == 1].groupby("band", observed=False).is_sql.agg(["size", "sum", "mean"])
slow = resp.loc[["4-24h", ">24h"]]
extra_sql = slow["size"].sum() * resp.loc["1-4h", "mean"] - slow["sum"].sum()
extra_won = extra_sql * won / counts[2]
extra_rev = extra_won * rev / won
slow_share = slow["size"].sum() / resp["size"].sum()
cr = lambda x: f"INR {x/1e7:.2f} crore"

def bar(labels, vals, title, name, fmt):
    fig, ax = plt.subplots(figsize=(8, 4), dpi=150)
    b = ax.barh(list(labels), list(vals), color="#1F5F99"); ax.invert_yaxis()
    ax.bar_label(b, labels=[fmt.format(v) for v in vals], padding=3, fontsize=9)
    ax.set_title(title, loc="left"); ax.set_xticks([]); ax.margins(x=.12)
    for s in ["top", "right", "bottom"]: ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(FIG / name); plt.close(fig)

bar(stages, counts, "Leads reaching each stage", "funnel.png", "{:,.0f}")
bar(src.index, src.ratio, "Won revenue / marketing spend", "source_ratio.png", "{:.1f}x")
bar(src.index, src.win_rate * 100, "Lead-to-win rate", "source_win_rate.png", "{:.1f}%")
bar(resp.index, resp["mean"] * 100, "MQL-to-SQL rate by first response time", "response_time.png", "{:.1f}%")

summary = (f"{counts[0]:,} leads produced {won} won deals ({won/counts[0]:.1%}), worth {cr(rev)} "
           f"against {cr(spend)} of marketing spend ({rev/spend:.1f}x).")
note = ("All data is synthetic. The channel and response-time effects were built into the generator, "
        "so these findings demonstrate the method and are not evidence about any real business.")
findings = [
    ("Largest losses", f"{counts[0]-counts[1]:,} leads ({1-counts[1]/counts[0]:.1%}) never become MQLs. "
     f"By rate, the weakest step is Opportunity to Won: only {won/counts[3]:.1%} close."),
    ("Response time", f"MQL-to-SQL conversion is {resp.loc['0-1h','mean']:.1%} within 1 hour and "
     f"{resp.loc['>24h','mean']:.1%} after 24 hours. {slow_share:.1%} of MQLs wait more than 4 hours."),
    ("Efficient channels", f"Referral returns {src.ratio['Referral']:.1f}x and Organic Search {src.ratio['Organic Search']:.1f}x; "
     f"Referral has the highest win rate ({src.win_rate['Referral']:.1%})."),
    ("Costly channels", f"Trade Show returns {src.ratio['Trade Show']:.1f}x and Paid Social {src.ratio['Paid Social']:.1f}x. "
     f"A Trade Show win costs INR {src.cpw['Trade Show']:,.0f}, against INR {src.cpw['Referral']:,.0f} for Referral."),
    ("Volume is not efficiency", f"Paid Search brings the most revenue ({cr(src.revenue['Paid Search'])}) but takes "
     f"{src.spend['Paid Search']/spend:.1%} of spend."),
]
actions = [
    ("Respond to every MQL within 4 hours", "Add routing alerts and an SLA; A/B test before full rollout.", "MQL-to-SQL rate, % within 4h", "Sales Ops"),
    ("Test a budget shift", "Move 10-15% of Paid Social and Trade Show budget to Referral and organic content, in steps.", "Cost per win, marginal win rate", "Marketing"),
    ("Tighten lead qualification", "Review MQL criteria and nurture leads that do not yet qualify.", "Lead-to-MQL and MQL-to-SQL", "Marketing + Sales"),
    ("Improve closing", "Review lost opportunities; add follow-up cadence for 'No response'.", "Opportunity-to-Won", "Sales leads"),
]
opportunity = (f"If MQLs now answered after 4 hours converted at the 1-4h rate, the model gives about "
               f"{extra_sql:.0f} more SQLs, {extra_won:.0f} more wins and {cr(extra_rev)} of revenue. "
               "This is an upper-bound style estimate: it assumes speed alone causes the gap and that later "
               "conversion rates and deal sizes stay the same.")
limits = ["Revenue / spend excludes sales cost, margin and delivery cost; it is not ROI.",
          "Average returns do not show what the next rupee in a channel would earn. Referral volume may not scale.",
          "Monthly win counts are small (26-48), so month-to-month swings should not be read as trends.",
          "Spend is by channel and month only; it cannot be split by region or segment."]

md = ["# Insights and recommendations", "", f"> {note}", "", summary, "", "## Findings"]
md += [f"- **{k}:** {v}" for k, v in findings]
md += ["", "## Recommendations", "| Action | How | Measure | Owner |", "|---|---|---|---|"]
md += ["| " + " | ".join(a) + " |" for a in actions]
md += ["", "## Estimated opportunity", opportunity, "", "## Limitations"] + [f"- {x}" for x in limits]
(ROOT / "reports/insights.md").write_text("\n".join(md) + "\n")

doc = Document()
doc.styles["Normal"].font.name = "Arial"; doc.styles["Normal"].font.size = Pt(10.5)
doc.add_heading("Lead Funnel Optimisation: Executive Report", 0)
doc.add_paragraph("2025 lead cohort. " + note).italic = True
doc.add_heading("Summary", 1); doc.add_paragraph(summary + " The first priority is faster response to MQLs; the second is a controlled test of channel budget.")

def table(rows):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
    for i, r in enumerate(rows):
        for j, v in enumerate(r): t.cell(i, j).text = str(v)

doc.add_heading("Funnel", 1)
table([["Stage", "Count", "% of previous"]] + [[s, f"{c:,}", "-" if i == 0 else f"{c/counts[i-1]:.1%}"] for i, (s, c) in enumerate(zip(stages, counts))])
doc.add_picture(str(FIG / "funnel.png"), width=Inches(5.8))
doc.add_heading("Findings", 1)
for k, v in findings: doc.add_paragraph(f"{k}: {v}", style="List Bullet")
doc.add_picture(str(FIG / "response_time.png"), width=Inches(5.8))
doc.add_heading("Channels", 1)
table([["Source", "Leads", "Wins", "Win rate", "Rev / spend"]] + [[i, f"{r.leads:,.0f}", f"{r.won:.0f}", f"{r.win_rate:.1%}", f"{r.ratio:.1f}x"] for i, r in src.iterrows()])
doc.add_picture(str(FIG / "source_ratio.png"), width=Inches(5.8))
doc.add_heading("Recommendations", 1); table([["Action", "How", "Measure", "Owner"]] + [list(a) for a in actions])
doc.add_heading("Estimated opportunity", 1); doc.add_paragraph(opportunity)
doc.add_heading("Limitations", 1)
for x in limits: doc.add_paragraph(x, style="List Bullet")
doc.save(ROOT / "reports/Executive_Report.docx")

# Static preview of the intended dashboard layout (not a Power BI screenshot)
fig = plt.figure(figsize=(14, 8), dpi=120)
fig.suptitle("Lead Funnel dashboard: layout mock-up (not a Power BI screenshot)", x=.02, ha="left", fontsize=15)
for i, (k, v) in enumerate([("Leads", f"{counts[0]:,}"), ("Won deals", f"{won}"), ("Win rate", f"{won/counts[0]:.1%}"), ("Revenue", cr(rev))]):
    fig.text(.07 + i * .24, .87, v, fontsize=20, color="#1F3A5F"); fig.text(.07 + i * .24, .84, k, fontsize=10)
for i, n in enumerate(["funnel", "response_time", "source_ratio", "source_win_rate"]):
    ax = fig.add_axes([.01 + (i % 2) * .5, .42 - (i // 2) * .41, .48, .39]); ax.imshow(plt.imread(FIG / f"{n}.png")); ax.axis("off")
fig.savefig(ROOT / "powerbi/dashboard_mockup.png"); plt.close(fig)
print("\n".join(md))
