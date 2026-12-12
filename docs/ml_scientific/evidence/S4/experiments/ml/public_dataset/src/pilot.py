"""Validation de la chaîne de fitting sur le préfixe officiel de 50 000 lignes."""
from .runtime import OUT, rss_mib, save
from .study import calibrated, distinct_sample, evaluate, fit_if, read_json, table


def run():
    out = OUT / "pilot"
    manifest = read_json(out / "data.json")
    columns = ["attempts_10min", "failures_10min", "hour", "unusual_ip"]
    d1, d2, d3 = (table(part, manifest) for part in ("D1", "D2", "D3"))
    rows = {}
    for positives in (0, 66, 650):
        fitting = distinct_sample(d1, 1320 - positives, positives)
        model, seconds = fit_if(fitting, columns, dict(n_estimators=50, max_samples=128,
                                                       random_state=42, contamination="auto"))
        threshold = calibrated(model, d2, columns)
        rows[str(positives)] = {"fit_seconds": seconds, "thresholds": threshold,
                               "d2": evaluate(model, d2, columns, threshold),
                               "d3": evaluate(model, d3, columns, threshold)}
    save(out / "smoke_fitting.json", {"scope": "préfixe court, sans warm-up de 30 jours",
                                     "fitting_rows": 1320, "features": columns, "runs": rows,
                                     "peak_rss_mib": rss_mib()})


if __name__ == "__main__":
    run()
