"""Use the same estimates in the manuscript, README, and source-flow table."""

import json

import pandas as pd
from gap_concentration import AUDIENCES, CRITICS
from rating_agreement import GOOGLE, RANDOM
from score_patterns import NAMES
from settings import CORE, LABELS, OUT, RAW, ROOT, SCORE_NAMES


def percent(x):
    return f"{x:.1f}"


def compare_audiences(films, tabs):
    # A dated Letterboxd score keeps the audience comparison on one source vintage.
    columns = {
        "Metacritic": "metacritic_score_100",
        "RT critics": "rt_critics_pct",
        "Letterboxd": "letterboxd_snapshot_stars_5",
        "IMDb": "imdb_user_score_10",
        "RT audience": "rt_audience_pct",
        "Google": "google_approval_pct",
    }
    matched = films.set_index("imdb_id")[list(columns.values())].dropna()
    matched.columns = list(columns)
    scores = matched.corr()
    audiences = list(columns)[2:]
    rows = []
    for i, first in enumerate(columns):
        for second in list(columns)[i + 1 :]:
            rows.append((first, second, len(matched), scores.at[first, second]))
    pairs = pd.DataFrame(rows, columns=["first", "second", "films", "pearson"])
    pairs.to_csv(tabs / "six_score_agreement.csv", index=False, float_format="%.8f")
    mixed = [
        (
            site,
            f"{scores.at[site, 'Metacritic']:.2f}",
            f"{scores.at[site, 'RT critics']:.2f}",
        )
        for site in audiences
    ]
    lay = pairs[pairs["first"].isin(audiences)].sort_values("pearson", ascending=False)
    public = [
        (f"{row.first} and {row.second}", f"{row.pearson:.2f}")
        for row in lay.itertuples()
    ]
    markdown = {}
    for name, table in [
        ("critic_audience_rows", mixed),
        ("audience_pair_rows", public),
    ]:
        markdown[name] = "\n".join("| " + " | ".join(row) + " |" for row in table)
        (tabs / f"{name}.tex").write_text(
            "".join(" & ".join(row) + r" \\" + "\n" for row in table)
        )
    numbers = {
        "matchedSix": len(matched),
        "criticsTogether": f"{scores.at['RT critics', 'Metacritic']:.2f}",
        "letterMeta": f"{scores.at['Letterboxd', 'Metacritic']:.2f}",
        "googleMetaSix": f"{scores.at['Google', 'Metacritic']:.2f}",
        "letterIMDb": f"{scores.at['Letterboxd', 'IMDb']:.2f}",
        "letterGoogle": f"{scores.at['Letterboxd', 'Google']:.2f}",
    }
    return numbers, markdown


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
        "thin": int(
            films.dropna(subset=["metacritic_score_100", "reelviews_score_5"]).shape[0]
        ),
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
    pcs = pd.read_csv(tabs / "components.csv")
    shares = (
        pcs[pcs.scale.eq("Standardized scores")].set_index("component").variance_pct
    )
    gaps = pd.read_csv(tabs / "film_disagreements.csv")
    large_gap = gaps.audience_minus_critic_percentile.abs().ge(20)
    prediction = pd.read_csv(tabs / "movielens_predictions.csv").query(
        "min_ratings == 100"
    )
    mean = prediction[prediction.target.eq("Mean stars")].set_index("predictor")
    approval = prediction[prediction.target.eq("Approval percentage")].set_index(
        "predictor"
    )
    details = pd.read_csv(tabs / "movielens_film_predictions.csv")
    split = details[details.audience_minus_critic_percentile.abs().ge(20)]
    split_errors = (
        split[["imdb_prediction", "four_score_average_prediction"]]
        .sub(split["movielens_mean_stars"], axis=0)
        .abs()
        .mean()
    )
    groups = pd.read_csv(tabs / "metadata_groups.csv")
    genres = groups.query("feature == 'genre' and sample == 'All films'").set_index(
        "group"
    )
    for genre in ["Musical", "Mystery", "Horror", "Sport"]:
        row = genres.loc[genre]
        audience = genre in ["Musical", "Mystery"]
        gap = (
            row.mean_imdb_minus_rt_audience
            if audience
            else row.mean_audience_minus_critics
        )
        nums[genre.lower() + "films"] = int(row.films)
        nums[genre.lower() + "gap"] = f"{abs(gap):.1f}"
    nums["thirdshare"] = f"{shares[3]:.1f}"
    nums.update(
        {
            "shared": f"{shares[1]:.0f}",
            "divide": f"{shares[2]:.0f}",
            "gapcount": int(large_gap.sum()),
            "gappct": f"{100*large_gap.mean():.0f}",
            "mlfilms": int(mean.films.iloc[0]),
            "votes": int(mean.ratings.iloc[0]),
            "randomsite": f"{mean.loc[NAMES, 'mae'].mean():.3f}",
            "imdb": f"{mean.loc['IMDb users', 'mae']:.3f}",
            "audblend": f"{mean.loc['Audience average', 'mae']:.3f}",
            "equal": f"{mean.loc['Four-source average', 'mae']:.3f}",
            "fitted": f"{mean.loc['Four sources, fitted weights', 'mae']:.3f}",
            "approvimdb": f"{approval.loc['IMDb users', 'mae']:.1f}",
            "approvequal": f"{approval.loc['Four-source average', 'mae']:.1f}",
            "splitfilms": len(split),
            "splitimdb": f"{split_errors['imdb_prediction']:.3f}",
            "splitequal": f"{split_errors['four_score_average_prediction']:.3f}",
        }
    )
    forecasts = pd.read_csv(tabs / "movielens_reelviews_predictions.csv").set_index(
        "predictor"
    )
    nums["reviewPredictionFilms"] = int(forecasts.films.iloc[0])
    for key, predictor in [
        ("reviewFour", "Four-source average"),
        ("reviewFive", "Five-source average"),
        ("reviewIMDb", "IMDb users"),
        ("reviewFourFit", "Four sources, fitted weights"),
        ("reviewFiveFit", "Five sources, fitted weights"),
    ]:
        nums[key] = f"{forecasts.at[predictor, 'mae']:.3f}"
    concentration = pd.read_csv(tabs / "gap_concentration.csv")
    deciles = concentration[concentration.top_pct.eq(10)].set_index(
        ["comparison", "weighting"]
    )
    for key, comparison in [("critic", CRITICS), ("audience", AUDIENCES)]:
        row = deciles.loc[(comparison, "Absolute")]
        nums[key + "HalfCount"] = int(row.films_for_half)
        nums[key + "TopShare"] = percent(row.share_pct)
        nums[key + "SquaredShare"] = percent(
            deciles.loc[(comparison, "Squared")].share_pct
        )
    nums["criticComponentTop"] = percent(
        deciles.loc[("Component 2", "Squared")].share_pct
    )
    nums["audComponentTop"] = percent(deciles.loc[("Component 3", "Squared")].share_pct)
    checks = pd.read_csv(tabs / "disagreement_across_sources.csv")
    check = checks[
        checks.top_pct.eq(10) & checks.selected_by.str.startswith("IMDb")
    ].iloc[0]
    nums["selectedCount"] = int(check.selected_films)
    nums["sameDirection"] = int(check.same_direction_films)
    nums["alsoExtreme"] = int(check.also_in_other_top_group)
    trim = (
        pd.read_csv(tabs / "trimmed_disagreement.csv")
        .query("removed_pct == 10")
        .set_index("genre")
    )
    for genre in ["Musical", "Mystery"]:
        nums[genre.lower() + "Trim"] = percent(
            abs(trim.loc[genre, "mean_signed_gap_points"])
        )
    audience = pd.read_csv(tabs / "audience_predictions.csv")
    shared = audience.query(
        "sample == 'Letterboxd and Google' and target == 'Mean stars'"
    ).set_index("predictor")
    nums["audienceFilms"] = int(shared.films.iloc[0])
    for key, model in [
        ("letterStars", "Letterboxd"),
        ("imdbStars", "IMDb"),
        ("googleStars", "Google"),
        ("blendStars", "Equal IMDb and Letterboxd"),
        ("fitStars", "IMDb and Letterboxd"),
    ]:
        nums[key] = f"{shared.at[model, 'mae']:.3f}"
    google = audience[audience["sample"].eq("Google")]
    verified = audience.query(
        "sample == 'Google with verified panel' and target == 'Mean stars'"
    ).set_index("predictor")
    nums["googleFilms"] = int(google.films.iloc[0])
    nums["verifiedFilms"] = int(verified.films.iloc[0])
    nums["verifiedError"] = f"{verified.at['Google', 'mae']:.3f}"
    nums["nativeLetterFilms"] = int(films.letterboxd_snapshot_stars_5.count())
    panel = (
        pd.read_csv(tabs / "random_panel_agreement.csv")
        .query("voters_per_movielens_panel == 50")
        .set_index("comparison")
    )
    for key, group in [("randomR", RANDOM), ("googlePanelR", GOOGLE)]:
        nums[key] = f"{panel.at[group, 'median_r']:.2f}"
    correlations = (
        pd.read_csv(tabs / "same_film_agreement.csv")
        .set_index(["first", "second"])
        .pearson
    )
    for name, first, second in [
        ("allVoteR", "Google approval", "MovieLens approval"),
        ("gCritic", "Google approval", "Metacritic critics"),
        ("mlCritic", "MovieLens approval", "Metacritic critics"),
        ("rtCritic", "RT audience approval", "Metacritic critics"),
        ("sameVoteR", "MovieLens mean stars", "MovieLens approval"),
    ]:
        nums[name] = f"{correlations.loc[(first, second)]:.2f}"
    google_meta = all_pairs.query(
        "source_a == 'Metacritic critics' and source_b == 'Google users'"
    ).iloc[0]
    nums["wideGoogleMeta"] = f"{google_meta.pearson:.2f}"
    nums["wideFilms"] = int(google_meta.films)
    genres = pd.read_csv(tabs / "google_critic_genres.csv").set_index("genre")
    for key in ["Action", "Drama"]:
        nums[key.lower() + "Rank"] = f"{abs(genres.at[key, 'mean_rank_gap']):.0f}"
    ranks = pd.read_csv(tabs / "google_critic_rank_gaps.csv")
    actual = ranks.google_minus_metacritic_rank
    r2 = (
        1
        - (actual - ranks.genre_decade_prediction).pow(2).sum()
        / (actual - ranks.training_mean_prediction).pow(2).sum()
    )
    nums["genreExplained"] = f"{100*r2:.0f}"
    within = pd.read_csv(tabs / "within_film_disagreement.csv")
    precision = pd.read_csv(tabs / "movielens_precision.csv").set_index("imdb_id")
    google_scores = films.set_index("imdb_id").loc[
        precision.index, "google_approval_pct"
    ]
    observed = precision.approval_pct.corr(google_scores)
    reliability = 1 - (
        precision.approval_se_pct_points.pow(2).mean() / precision.approval_pct.var()
    )
    nums["rawApprovalR"] = f"{observed:.3f}"
    nums["correctedApprovalR"] = f"{observed / reliability**0.5:.3f}"
    nums["approvalReliability"] = f"{100 * reliability:.1f}"
    nums["medianStarSE"] = f"{precision.mean_stars_se.median():.3f}"
    nums["medianApprovalSE"] = f"{precision.approval_se_pct_points.median():.1f}"
    ground = precision.loc["tt0107048"]
    nums["groundVotes"] = int(ground.ratings)
    nums["groundMean"] = f"{ground.mean_stars:.2f}"
    nums["groundSE"] = f"{ground.mean_stars_se:.3f}"
    dated = pd.read_csv(OUT / "dated_scores.csv")
    ground_counts = dated[dated.imdb_id.eq("tt0107048")].set_index("source")
    nums["groundLetterVotes"] = int(ground_counts.at["Letterboxd", "rating_count"])
    nums["groundRTVotes"] = int(
        ground_counts.at["Rotten Tomatoes audience", "rating_count"]
    )
    coverage = pd.Series(
        {label: int(films[SCORE_NAMES[key]].count()) for key, label in LABELS.items()},
        name="films_with_score",
    ).sort_values(ascending=False, kind="stable")
    nums["scoreCount"] = int(coverage.sum())
    audit = pd.read_csv(tabs / "google_panel_audit.csv").query("verified")
    confirmed = films.set_index("imdb_id").loc[audit.imdb_id]
    nums["verifiedCriticR"] = (
        f"{confirmed.google_approval_pct.corr(confirmed.metacritic_score_100):.2f}"
    )
    nums["verifiedMovieLensR"] = (
        f"{confirmed.google_approval_pct.corr(precision.approval_pct):.2f}"
    )
    nums["farVotes"] = f"{within.two_star_difference_pct.mean():.0f}"
    groups = pd.read_csv(tabs / "later_taste_gaps.csv").query(
        "lower_votes >= 10 and upper_votes >= 10"
    )
    for key, selected in [("action", groups.action), ("other", ~groups.action)]:
        gap = groups.loc[selected, "upper_minus_lower_stars"]
        nums[key + "LaterCount"] = int(len(gap))
        nums[key + "LaterGap"] = f"{gap.mean():+.2f}"
    titles = groups.set_index("imdb_id")
    nums["missionUpper"] = f"{titles.at['tt0117060', 'upper_mean_stars']:.2f}"
    nums["missionLower"] = f"{titles.at['tt0117060', 'lower_mean_stars']:.2f}"
    nums["groundUpper"] = f"{titles.at['tt0107048', 'upper_mean_stars']:.2f}"
    activity = (
        pd.read_csv(tabs / "viewer_activity_agreement.csv")
        .query("target == 'metacritic_score_100'")
        .set_index("prior_ratings")
    )
    nums["activityFilms"] = int(activity.films.iloc[0])
    nums["fewRatingsR"] = f"{activity.at['1 to 20', 'median_r']:.2f}"
    nums["manyRatingsR"] = f"{activity.at['200 or more', 'median_r']:.2f}"
    core_and_google = films[
        [SCORE_NAMES[k] for k in [*CORE, "p_google_likes"]]
    ].dropna()
    google_meta_r = core_and_google.google_approval_pct.corr(
        core_and_google.metacritic_score_100
    )
    nums["fiveFilms"] = int(len(core_and_google))
    nums["fiveGoogleMeta"] = f"{google_meta_r:.2f}"
    for key, left, right in [
        ("fiveCritics", "metacritic_score_100", "rt_critics_pct"),
        ("fiveAudiences", "imdb_user_score_10", "rt_audience_pct"),
        ("fiveMetaIMDb", "metacritic_score_100", "imdb_user_score_10"),
    ]:
        nums[key] = f"{core_and_google[left].corr(core_and_google[right]):.2f}"
    matched_numbers, matched_tables = compare_audiences(films, tabs)
    nums.update(matched_numbers)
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
    coverage.rename_axis("source").to_csv(tabs / "source_coverage.csv")
    six = films.dropna(
        subset=[SCORE_NAMES[k] for k in [*CORE, "p_google_likes", "letterboxd_rating"]]
    )
    lowest = all_pairs.query("films >= 500 and status == 'reported'").nsmallest(
        3, "pearson"
    )
    overlap = films.dropna(subset=["reelviews_stars_4"])
    three = overlap.dropna(subset=["metacritic_score_100", "google_approval_pct"])
    stars = three.reelviews_stars_4
    google_rt = core_and_google.google_approval_pct.corr(core_and_google.rt_critics_pct)
    nums.update(
        {
            "scoreTypes": str(len(coverage)),
            "majorSources": "\n".join(
                f"| {name} | {n:,} |" for name, n in coverage.head(7).items()
            ),
            "lowPairs": "\n".join(
                f"| {r.source_a} and {r.source_b} | {r.films:,} | {r.pearson:.2f} |"
                for r in lowest.itertuples()
            ),
            "reviews": f"{len(overlap):,}",
            "reviewMeta": f"{overlap.metacritic_score_100.count():,}",
            "reviewThree": f"{len(three):,}",
            "reviewGoogleR": f"{stars.corr(three.google_approval_pct):.2f}",
            "reviewMetaR": f"{stars.corr(three.metacritic_score_100):.2f}",
            "fiveGoogleRT": f"{google_rt:.2f}",
            "sixFilms": f"{len(six):,}",
            "medianPair": f"{all_pairs.pearson.median():.2f}",
        }
    )
    approval = google[google.target.str.startswith("At least")].pivot(
        index="target", columns="predictor", values="mae"
    )
    nums["thresholdRows"] = "\n".join(
        f"| {threshold:g} stars | {approval.at[target, 'Google']:.2f} |"
        f" {approval.at[target, 'IMDb']:.2f} |"
        for threshold, target in [
            (3, "At least 3 stars"),
            (3.5, "At least 3.5 stars"),
            (4, "At least 4 stars"),
        ]
    )
    nums.update(matched_tables)
    template = (ROOT / "docs/readme_template.md").read_text()
    examples = films.set_index("imdb_id").loc[
        ["tt5697572", "tt5727208", "tt1702443", "tt1340800"]
    ]
    film_rows = [
        f"| *{f.film}* ({f.release_year}) | {f.imdb_user_score_10:.1f} |"
        f" {f.rt_audience_pct:.0f}% | {f.rt_critics_pct:.0f}% |"
        f" {f.metacritic_score_100:.0f} |"
        for f in examples.itertuples()
    ]
    template = template.replace("{{filmRows}}", "\n".join(film_rows))
    for name, value in nums.items():
        template = template.replace("{{" + name + "}}", value)
    if "{{" in template:
        raise ValueError("Unfilled result in README")
    (ROOT / "README.md").write_text(template)


if __name__ == "__main__":
    report()
