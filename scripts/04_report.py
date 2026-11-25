"""Use the same estimates in the manuscript, README, and source-flow table."""

import json

import pandas as pd
from settings import OUT, RAW, ROOT


def percent(x):
    return f"{x:.1f}"


def report():
    tabs = ROOT / "tabs"
    common = pd.read_csv(tabs / "common_films.csv")
    higher = pd.read_csv(tabs / "review_count_sensitivity.csv")
    all_pairs = pd.read_csv(tabs / "platform_pairs.csv")
    films = pd.read_csv(OUT / "films.csv")
    panels = pd.read_csv(OUT / "panel_rows.csv")
    for dataset, key, label in [
        (panels, "decision", "panel"),
        (films, "rt_match", "film"),
    ]:
        counts = (
            dataset[key]
            .value_counts()
            .rename_axis("decision")
            .reset_index(name="count")
        )
        counts.insert(0, "unit", label)
        counts.to_csv(tabs / f"{label}_flow.csv", index=False)

    def pair(a, b):
        return common[(common.source_a == a) & (common.source_b == b)].iloc[0]

    aud = pair("IMDb users", "Rotten Tomatoes audience")
    cross = pair("IMDb users", "Rotten Tomatoes critics")
    critics = pair("Rotten Tomatoes critics", "Metacritic critics")
    thin = all_pairs[
        (all_pairs.source_a == "Metacritic critics")
        & (all_pairs.source_b == "ReelViews")
    ].iloc[0]
    cross_group = common.loc[
        common.source_a.str.contains("critics")
        != common.source_b.str.contains("critics"),
        "pearson",
    ]
    nums = {
        "rows": len(panels),
        "accepted": int(panels.decision.eq("eligible").sum()),
        "films": len(films),
        "linked": int(films.rt_match.eq("matched").sum()),
        "common": int(aud.films),
        "possible": int(aud.possible_orders),
        "goodpairs": int(all_pairs.status.eq("reported").sum()),
        "allpairs": len(all_pairs),
        "thin": int(thin.films),
        "strict": int(higher.films.iloc[0]),
        "recovered": int(pd.read_csv(tabs / "recovery.csv").recovered.sum()),
        "audr": f"{aud.pearson:.2f}",
        "criticsr": f"{critics.pearson:.2f}",
        "crossr": f"{cross.pearson:.2f}",
        "audrev": percent(aud.reversal_pct),
        "crossrev": percent(cross.reversal_pct),
        "criticrev": percent(critics.reversal_pct),
        "audties": percent(100 * aud.ties / aud.possible_orders),
        "lowcross": f"{cross_group.min():.2f}",
        "highcross": f"{cross_group.max():.2f}",
    }
    nums = {k: f"{v:,}" if isinstance(v, int) else v for k, v in nums.items()}
    (tabs / "numbers.tex").write_text(
        "".join("\\newcommand{\\ms" + k + "}{" + v + "}\n" for k, v in nums.items())
    )
    sections = [
        r"\begin{tabular}{lrrr}",
        r"\toprule",
        r"Scores compared & Pearson & Spearman & Reversed \\",
        r"\midrule",
    ]
    for row in common.itertuples():
        sections.append(
            f"{row.source_a} / {row.source_b} & {row.pearson:.2f}"
            f" & {row.spearman:.2f} & {row.reversal_pct:.1f}" + r"\% \\"
        )
    sections.extend([r"\bottomrule", r"\end{tabular}"])
    (tabs / "common_films.tex").write_text("\n".join(sections) + "\n")
    cards = json.loads((RAW / "rt_scorecards.json").read_text())
    case = []
    for obj in cards:
        f = films.loc[films.panel_rt_path.eq(obj["url"].split(".com/")[1])].iloc[0]
        case.append(
            {
                "film": f.film,
                "release_year": int(f.release_year),
                "google_panel_pct": int(f.rt_unlabeled_pct),
                "rt_critics_2020_pct": f.rt_critics_pct,
                "rt_audience_2020_pct": f.rt_audience_pct,
                "retrieved": obj["retrieved"],
                "rt_critics_at_retrieval_pct": obj["critics"]
                .get("scorePercent", "")
                .rstrip("%"),
                "rt_audience_at_retrieval_pct": obj["audience"]
                .get("scorePercent", "")
                .rstrip("%"),
                "source_url": obj["url"],
            }
        )
    pd.DataFrame(case).to_csv(
        tabs / "score_examples.csv", index=False, float_format="%.0f"
    )
    template = (ROOT / "docs/readme_template.md").read_text()
    for name, value in nums.items():
        template = template.replace("{{" + name + "}}", value)
    if "{{" in template:
        raise ValueError("Unfilled result in README")
    (ROOT / "README.md").write_text(template)


if __name__ == "__main__":
    report()
