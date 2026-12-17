import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "phase2_cleaning" / "trains_clean.csv"
CHARTS = HERE / "charts"
CHARTS.mkdir(exist_ok=True)

FEATS = [
    "sch_arr_hour", "dwell_time_min", "station_daily_trains",
    "windspeed_kmph", "precip_mm", "humidity", "pressure", "cloudcover",
]
SHORT = ["Arr hr", "log1p(Dwell)", "Stn trains", "Wind", "log1p(Rain)", "Humidity", "Pressure", "Cloud %"]
K_BEST = 3
NAMES = {
    0: "Overcast\nHumid",
    1: "Monsoon Rain\n& Wind",
    2: "Clear / Partly\nCloudy Calm",
}
COLORS = ["#7f8c8d", "#c0392b", "#2ca02c"]

plt.rcParams.update({
    "figure.dpi": 130,
    "savefig.dpi": 150,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
})


def main():
    df = pd.read_csv(DATA, dtype={"train_number": str})
    X = df[FEATS].copy()
    X["precip_mm"] = np.log1p(X["precip_mm"])
    X["dwell_time_min"] = np.log1p(X["dwell_time_min"])
    X_sc = StandardScaler().fit_transform(X)

    rng = np.random.RandomState(42)
    sil_idx = rng.choice(len(X_sc), size=min(4000, len(X_sc)), replace=False)
    sub_idx = rng.choice(len(X_sc), size=2500, replace=False)

    ks = list(range(2, 9))
    rows = []
    for k in ks:
        km = KMeans(n_clusters=k, random_state=42, n_init=30).fit(X_sc)
        vc = pd.Series(km.labels_).value_counts()
        rows.append({
            "k": k,
            "inertia": round(km.inertia_, 1),
            "silhouette": round(silhouette_score(X_sc[sil_idx], km.labels_[sil_idx]), 4),
            "davies_bouldin": round(davies_bouldin_score(X_sc, km.labels_), 4),
            "calinski_harabasz": round(calinski_harabasz_score(X_sc, km.labels_), 1),
            "min_share_pct": round(vc.min() / len(df) * 100, 1),
        })
    metrics = pd.DataFrame(rows)
    metrics.to_csv(HERE / "k_metrics.csv", index=False)
    print(metrics.to_string(index=False))

    km_best = KMeans(n_clusters=K_BEST, random_state=42, n_init=30).fit(X_sc)
    labels = km_best.labels_

    # Seed stability + Ward + GMM
    aris = [
        adjusted_rand_score(
            labels,
            KMeans(n_clusters=K_BEST, random_state=s, n_init=30).fit(X_sc).labels_,
        )
        for s in [0, 1, 7, 123, 999]
    ]
    ward = AgglomerativeClustering(n_clusters=K_BEST, linkage="ward").fit(X_sc[sub_idx])
    ari_ward = adjusted_rand_score(labels[sub_idx], ward.labels_)
    sil_ward = silhouette_score(X_sc[sub_idx], ward.labels_)
    gmm_lbl = GaussianMixture(
        n_components=K_BEST, covariance_type="full", random_state=42, n_init=3
    ).fit_predict(X_sc)
    print(f"\nSeed ARI min={min(aris):.4f}, mean={np.mean(aris):.4f}")
    print(f"Ward vs KM ARI={ari_ward:.4f} (Ward Sil={sil_ward:.4f})")
    print(f"GMM Sil={silhouette_score(X_sc[sil_idx], gmm_lbl[sil_idx]):.4f}, ARI vs KM={adjusted_rand_score(labels, gmm_lbl):.4f}")

    # Weather-only ablation (shows weather drives the k=3 partition)
    w_feats = ["windspeed_kmph", "precip_mm", "humidity", "pressure", "cloudcover"]
    Xw = df[w_feats].copy()
    Xw["precip_mm"] = np.log1p(Xw["precip_mm"])
    Xw_sc = StandardScaler().fit_transform(Xw)
    km_w = KMeans(n_clusters=K_BEST, random_state=42, n_init=30).fit(Xw_sc)
    sil_w = silhouette_score(Xw_sc[sil_idx], km_w.labels_[sil_idx])
    ari_w = adjusted_rand_score(labels, km_w.labels_)
    print(f"Weather-only (5 feats) k={K_BEST}: Sil={sil_w:.4f}, ARI vs full-8={ari_w:.4f}")

    # Post-hoc tests
    ct = pd.crosstab(labels, df["class"])
    chi2, p_chi2, dof, _ = stats.chi2_contingency(ct)
    cramers_v = np.sqrt(chi2 / (len(df) * (min(ct.shape) - 1)))
    kw_h, p_kw = stats.kruskal(*[df.loc[labels == c, "arr_delay"].values for c in range(K_BEST)])
    print(f"Chi2={chi2:.2f} (dof={dof}, p={p_chi2:.2e}, V={cramers_v:.4f}) | KW H={kw_h:.2f} (p={p_kw:.2e})")

    # Save cluster summary
    out = df.copy()
    out["cluster"] = labels
    out.groupby("cluster").agg(
        n=("class", "count"),
        delay_rate_pct=("class", lambda s: round(s.mean() * 100, 2)),
        mean_delay=("arr_delay", lambda s: round(s.mean(), 1)),
        median_delay=("arr_delay", lambda s: round(s.median(), 1)),
        **{f: (f, lambda s: round(s.mean(), 2)) for f in FEATS},
    ).to_csv(HERE / "cluster_profiles.csv")

    # PCA 2D
    pca = PCA(n_components=2, random_state=42)
    pcs = pca.fit_transform(X_sc)
    ev = pca.explained_variance_ratio_ * 100

    # Chart 1: k validation
    fig, ax = plt.subplots(1, 3, figsize=(15.4, 4.3))
    for a, col, ttl, mk, clr in [
        (ax[0], "inertia", "Elbow Method", "o", "#1f77b4"),
        (ax[1], "silhouette", "Silhouette (higher = better)", "s", "#2ca02c"),
        (ax[2], "davies_bouldin", "Davies-Bouldin (lower = better)", "^", "#9467bd"),
    ]:
        a.plot(metrics["k"], metrics[col], marker=mk, lw=2.1, color=clr)
        a.axvline(K_BEST, color="#d9534f", ls="--", lw=1.4, label=f"k = {K_BEST}")
        a.set_xticks(ks)
        a.set_xlabel("k")
        a.set_title(f"Trains: {ttl}")
        a.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "01_k_validation.png", bbox_inches="tight")
    plt.close(fig)

    # Chart 2: PCA + Post-hoc delay rate
    fig, ax = plt.subplots(1, 2, figsize=(13.8, 5.1))
    p_idx = rng.choice(len(pcs), size=min(5000, len(pcs)), replace=False)
    for c in range(K_BEST):
        m = labels[p_idx] == c
        ax[0].scatter(
            pcs[p_idx][m, 0], pcs[p_idx][m, 1],
            s=11, alpha=0.40, color=COLORS[c],
            label=f"C{c}: {NAMES[c].replace(chr(10), ' ')} (n={(labels == c).sum():,})",
        )
    cents = pca.transform(km_best.cluster_centers_)
    ax[0].scatter(cents[:, 0], cents[:, 1], s=150, c="black", marker="X", edgecolors="white", lw=1.2, zorder=5, label="Centroid")
    ax[0].set_xlabel(f"PC1 ({ev[0]:.1f}% var.)")
    ax[0].set_ylabel(f"PC2 ({ev[1]:.1f}% var.)")
    ax[0].set_title(f"Trains: K-Means (k={K_BEST}) in PCA 2D ({ev.sum():.1f}% var.)")
    ax[0].legend(fontsize=7.6, markerscale=1.6)

    g = out.groupby("cluster").agg(n=("class", "count"), rate=("class", lambda s: s.mean() * 100), avg=("arr_delay", "mean"))
    base = df["class"].mean() * 100
    bars = ax[1].bar(
        [f"C{c}\n{NAMES[c]}" for c in g.index],
        g["rate"], color=[COLORS[c] for c in g.index],
        edgecolor="black", lw=0.55, width=0.56,
    )
    ax[1].axhline(base, color="#d9534f", ls="--", lw=1.4, label=f"Overall ({base:.2f}%)")
    for b, (_, r) in zip(bars, g.iterrows()):
        ax[1].text(
            b.get_x() + b.get_width() / 2, r["rate"] + 1.0,
            f"{r['rate']:.1f}%\n(avg {r['avg']:.1f}m\nn={int(r['n']):,})",
            ha="center", va="bottom", fontsize=7.8,
        )
    ax[1].set_ylim(0, g["rate"].max() * 1.35)
    ax[1].set_ylabel("Delay rate (% >= 15 min)")
    ax[1].set_title(f"Trains: Post-Hoc Delay Rate (\u03c7\u00b2 p = {p_chi2:.1e})")
    ax[1].legend()
    ax[1].grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(CHARTS / "02_pca_and_delay_rate.png", bbox_inches="tight")
    plt.close(fig)

    # Chart 3: Centroid heatmap + Ward dendrogram
    fig, ax = plt.subplots(1, 2, figsize=(14.4, 4.9), gridspec_kw={"width_ratios": [1.15, 1.0]})
    C = km_best.cluster_centers_
    im = ax[0].imshow(C, cmap="RdBu_r", vmin=-3.0, vmax=3.0, aspect="auto")
    ax[0].set_xticks(range(len(FEATS)))
    ax[0].set_xticklabels(SHORT, rotation=28, ha="right")
    ax[0].set_yticks(range(K_BEST))
    ax[0].set_yticklabels([f"C{c}: {NAMES[c].splitlines()[0]}" for c in range(K_BEST)])
    for r_i in range(C.shape[0]):
        for c_i in range(C.shape[1]):
            v = C[r_i, c_i]
            ax[0].text(c_i, r_i, f"{v:+.2f}", ha="center", va="center", color="white" if abs(v) > 1.65 else "black", fontsize=8.4, fontweight="bold")
    fig.colorbar(im, ax=ax[0], fraction=0.042, pad=0.03).set_label("Centroid z-score")
    ax[0].set_title("Trains: Standardized Cluster Centroids")
    ax[0].grid(False)

    Z = linkage(X_sc[sub_idx], method="ward")
    dendrogram(Z, truncate_mode="lastp", p=16, leaf_rotation=45, leaf_font_size=7.6, show_contracted=True, ax=ax[1])
    cut_y = (Z[-(K_BEST - 1), 2] + Z[-K_BEST, 2]) / 2
    ax[1].axhline(cut_y, color="#d9534f", ls="--", lw=1.3, label=f"Cut \u2248 k={K_BEST}")
    ax[1].set_xlabel("Merged cluster size (n=2,500 sample)")
    ax[1].set_ylabel("Ward distance")
    ax[1].set_title(f"Trains: Ward Dendrogram (ARI vs KM = {ari_ward:.2f})")
    ax[1].legend()
    ax[1].grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(CHARTS / "03_centroids_and_dendrogram.png", bbox_inches="tight")
    plt.close(fig)

    print(f"Saved outputs to {HERE}")


if __name__ == "__main__":
    main()