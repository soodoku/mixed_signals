from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
OUT = ROOT / "data/derived"
LABELS = {
    "IMDb_rating": "IMDb users",
    "rt_audience": "Rotten Tomatoes audience",
    "rt_critics": "Rotten Tomatoes critics",
    "meta_critic_rating": "Metacritic critics",
    "p_google_likes": "Google users",
    "vudu_rating": "Vudu",
    "letterboxd_rating": "Letterboxd",
    "film_affinity_rating": "FilmAffinity",
    "trakt_rating": "Trakt",
    "apple_rating": "iTunes",
    "bluray_rating": "Blu-ray.com",
    "movie_insider_rating": "Movie Insider",
    "reelviews_stars_4": "ReelViews (James Berardinelli)",
    "indie_wire_rating": "IndieWire",
    "fandor_rating": "Fandor",
    "allmovie_rating": "AllMovie",
    "class_movie_rating": "Classic Movie Hub",
    "ringos_rating": "RingosTrack",
    "french_films_rating": "French Films",
    "original_film_rating": "Original Film Art",
}
CORE = ["IMDb_rating", "rt_audience", "rt_critics", "meta_critic_rating"]
MIN_FILMS = 100

SCORE_NAMES = {
    "IMDb_rating": "imdb_user_score_10",
    "rt_audience": "rt_audience_pct",
    "rt_critics": "rt_critics_pct",
    "meta_critic_rating": "metacritic_score_100",
    "p_google_likes": "google_approval_pct",
    "rt_google_unlabeled": "rt_unlabeled_pct",
    "vudu_rating": "vudu_score_5",
    "letterboxd_rating": "letterboxd_score_5",
    "film_affinity_rating": "filmaffinity_score_10",
    "trakt_rating": "trakt_pct",
    "apple_rating": "itunes_score_5",
    "bluray_rating": "bluray_score_10",
    "movie_insider_rating": "movie_insider_score_5",
    "reelviews_rating": "reelviews_score_5",
    "reelviews_stars_4": "reelviews_stars_4",
    "indie_wire_rating": "indiewire_score_5",
    "fandor_rating": "fandor_score_5",
    "allmovie_rating": "allmovie_score_10",
    "class_movie_rating": "classic_movie_hub_score_10",
    "ringos_rating": "ringostrack_score_10",
    "french_films_rating": "french_films_score_5",
    "original_film_rating": "original_film_art_score_5",
}
