"""Training-history audience clusters and directed movie graph."""
import gc
import numpy as np
import pandas as pd
import networkx as nx
import joblib
import json
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA

from src.runtime import ART, PROCESSED, setup, table, figure, plt, log
from src.project import ROOT, write_json


def analyse_clusters(config, fixed_k=None):
    setup()
    prefix = "demo_" if fixed_k is not None else ""
    train = pd.read_parquet(PROCESSED / "train.parquet")
    movies = pd.read_parquet(PROCESSED / "movies.parquet")
    genres = movies[["movie_id", "genres"]].copy()
    genres["genre"] = genres.genres.str.split("|")
    genres["weight"] = 1. / genres.genre.map(len)
    genres = genres.explode("genre")
    liked = train[train.rating >= 4]
    expanded = liked[["user_id", "movie_id"]].merge(genres[["movie_id", "genre", "weight"]], on="movie_id", validate="many_to_many")
    profiles = expanded.groupby(["user_id", "genre"]).weight.sum().unstack(fill_value=0)
    liked_counts = liked.groupby("user_id").size()
    profiles = profiles.loc[profiles.index.intersection(liked_counts[liked_counts >= 5].index)]
    profiles = profiles.div(profiles.sum(axis=1), axis=0)
    scaler = StandardScaler()
    X = scaler.fit_transform(profiles)
    del expanded
    gc.collect()
    ks = [fixed_k] if fixed_k is not None else config["pipeline"]["cluster_k"]
    results, labels_by_key, fitted = [], {}, {}
    for k in ks:
        if not 2 <= k < len(profiles):
            raise ValueError("Require 2 <= clusters < eligible users")
        for name in ["kmeans", "hierarchical"]:
            estimator = KMeans(n_clusters=k, n_init=10, random_state=42) if name == "kmeans" else AgglomerativeClustering(n_clusters=k, linkage="ward", memory=str(ROOT / ".cache/ward"))
            labels = estimator.fit_predict(X)
            score = silhouette_score(X, labels, sample_size=min(config["pipeline"]["silhouette_sample"], len(profiles)), random_state=42)
            key = f"{name}_{k}"
            labels_by_key[key], fitted[key] = labels, estimator
            results.append({"key": key, "algorithm": name, "k": k, "silhouette": float(score), "inertia": float(estimator.inertia_) if name == "kmeans" else None})
            log(f"Clusters {key}: silhouette={score:.4f}")
    survey = pd.DataFrame(results)
    best = survey.sort_values(["silhouette", "k", "algorithm"], ascending=[False, True, True]).iloc[0]
    labels = labels_by_key[best.key]
    assignment = pd.DataFrame({"user_id": profiles.index, "cluster": labels, "liked_count": liked_counts.reindex(profiles.index).values})
    assignment.to_parquet(ART / f"{prefix}user_clusters.parquet", index=False)
    profiles.to_parquet(ART / f"{prefix}genre_profiles.parquet")
    means = profiles.assign(cluster=labels).groupby("cluster").mean()
    rows = []
    for cluster, series in means.iterrows():
        top = series.sort_values(ascending=False).head(3)
        rows.append({"cluster": int(cluster), "users": int(np.sum(labels == cluster)), "name": " / ".join(top.index[:2]),
                     "top_genres": " / ".join(top.index), "top_share": float(top.iloc[0]), "mean_liked_count": float(assignment.loc[assignment.cluster == cluster, "liked_count"].mean())})
    table(survey, prefix + "clustering_survey")
    table(pd.DataFrame(rows), prefix + "cluster_portraits")
    table(means.reset_index(), prefix + "cluster_genre_means")
    selected = {"algorithm": best.algorithm, "k": int(best.k), "silhouette": float(best.silhouette), "users": len(profiles),
                "excluded_train_users_fewer_than_5_likes": int(train.user_id.nunique() - len(profiles)),
                "profile": "fractionally weighted liked-genre shares; >=5 liked movies; StandardScaler train-only",
                "selection": "highest silhouette; tie fewer clusters then algorithm name", "silhouette_sample": min(config["pipeline"]["silhouette_sample"], len(profiles))}
    joblib.dump({"scaler": scaler, "model": fitted[best.key], "genre_columns": list(profiles.columns)}, ART / f"{prefix}clusters.joblib")
    write_json(ART / f"{prefix}cluster_selection.json", selected)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    kmeans = survey[survey.algorithm == "kmeans"]
    axes[0].plot(kmeans.k, kmeans.inertia, marker="o")
    axes[0].set(xlabel="Số cụm", ylabel="Tổng bình phương khoảng cách", title="Elbow hỗ trợ đánh giá mức giảm inertia")
    for name, group in survey.groupby("algorithm"):
        axes[1].plot(group.k, group.silhouette, marker="o", label=name)
    axes[1].legend()
    axes[1].set(xlabel="Số cụm", ylabel="Silhouette", title=f"Chọn {best.algorithm}, k={best.k}, silhouette={best.silhouette:.3f}")
    figure(fig, prefix + "11_cluster_selection")
    fig, ax = plt.subplots(figsize=(11, max(3.5, len(means) * .6)))
    import seaborn as sns
    sns.heatmap(means * 100, ax=ax, cmap="YlGnBu", annot=True, fmt=".0f", cbar_kws={"label": "Tỷ trọng thể loại (%)"})
    ax.set(xlabel="Thể loại", ylabel="Cụm", title="Chân dung cụm tính từ lịch sử thích trong train")
    figure(fig, prefix + "12_cluster_portraits")
    projected = PCA(n_components=2, random_state=42).fit_transform(X)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(projected[:, 0], projected[:, 1], c=labels, s=5, alpha=.35, cmap="tab10")
    ax.set(xlabel="PCA 1 (minh họa)", ylabel="PCA 2 (minh họa)", title=f"{len(profiles):,} người dùng đủ lịch sử được phân cụm")
    figure(fig, prefix + "13_cluster_projection")
    if fixed_k is None:
        graph_analysis(movies)
    return selected


def graph_analysis(movies):
    rules = json.loads((ART / "rules.json").read_text(encoding="utf-8"))["rules"]
    graph = nx.DiGraph()
    for rule in rules:
        if len(rule["antecedent"]) == len(rule["consequent"]) == 1:
            graph.add_edge(rule["antecedent"][0], rule["consequent"][0], weight=rule["lift"], confidence=rule["confidence"], support=rule["support"])
    if not graph:
        raise ValueError("No singleton-to-singleton rule edges for graph")
    pagerank = nx.pagerank(graph, weight="weight")
    lookup = movies.set_index("movie_id").title.to_dict()
    rows = [{"movie_id": int(node), "title": lookup[node], "in_degree": graph.in_degree(node), "out_degree": graph.out_degree(node), "pagerank": float(pagerank[node])} for node in graph]
    centrality = pd.DataFrame(rows).sort_values(["pagerank", "movie_id"], ascending=[False, True])
    table(centrality, "movie_centrality")
    nodes = list(map(int, centrality.head(35).movie_id))
    display_graph = graph.subgraph(nodes).copy()
    ordered_edges = sorted(display_graph.edges(data=True), key=lambda row: row[2]["weight"], reverse=True)[:100]
    visual = nx.DiGraph()
    visual.add_nodes_from(nodes)
    visual.add_edges_from(ordered_edges)
    positions = nx.spring_layout(visual, seed=42, k=.65)
    fig, ax = plt.subplots(figsize=(12, 8))
    nx.draw_networkx_nodes(visual, positions, ax=ax, node_size=[200 + 18000 * pagerank[node] for node in visual], node_color="#bfdbfe", edgecolors="#1d4ed8")
    nx.draw_networkx_edges(visual, positions, ax=ax, alpha=.22, arrows=True, arrowsize=7)
    nx.draw_networkx_labels(visual, positions, labels={node: str(node) for node in visual}, font_size=8, ax=ax)
    ax.set_title(f"Mạng đầy đủ: {graph.number_of_nodes()} phim, {graph.number_of_edges()} cạnh; hình hiển thị tối đa 35 phim/100 cạnh")
    ax.axis("off")
    figure(fig, "14_movie_network")
    output = {"nodes": rows, "edges": [{"source": int(a), "target": int(b), **attributes} for a, b, attributes in graph.edges(data=True)],
              "display_positions": {str(node): list(map(float, pos)) for node, pos in positions.items()}, "display_nodes": nodes,
              "definition": "directed singleton rules; weight=lift; PageRank weighted by lift; longer antecedents excluded from graph only"}
    write_json(ART / "movie_graph.json", output)
    log(f"Graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} directed rule edges")
