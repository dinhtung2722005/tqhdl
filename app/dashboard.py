"""CineScope: a compact audience and explainable movie recommendation dashboard."""
from pathlib import Path
import sys
import json
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.recommendation.engine import RuleRecommender
from src.data.schema import AGE_LABELS

st.set_page_config(page_title="CineScope · PT10", page_icon="🎬", layout="wide")
st.markdown("""<style>
.block-container{padding-top:1.3rem;padding-bottom:1rem;max-width:1600px}
h1{font-size:2.05rem!important;letter-spacing:-.04em}h3{font-size:1.1rem!important}
[data-testid="stMetric"]{background:#f5f8ff;border:1px solid #e1e8f7;border-radius:12px;padding:10px 14px}
[data-testid="stMetricValue"]{font-size:1.7rem}.stCaption{color:#64748b}
[data-testid="stSidebar"]{background:#f3f6fc}div[data-testid="stVerticalBlock"]{gap:.65rem}
</style>""", unsafe_allow_html=True)

ART = ROOT / "artifacts"
if not (ART / "evaluation.json").exists():
    st.title("CineScope")
    st.info("Chưa có bộ kết quả đã kiểm chứng. Chạy pipeline trước khi mở dashboard.")
    st.code(r".\.venv\Scripts\python.exe scripts\run_pipeline.py")
    st.stop()


@st.cache_resource
def load_assets(version):
    def read(name):
        return json.loads((ART / name).read_text(encoding="utf-8"))
    rules = read("rules.json")
    histories = {row["user_id"]: row for row in read("histories.json")["users"]}
    return {
        "rules": rules, "engine": RuleRecommender(rules["rules"], rules["popularity"], rules["catalog"]),
        "histories": histories, "graph": read("movie_graph.json"), "evaluation": read("evaluation.json"),
        "users": pd.read_parquet(ROOT / "data/processed/users.parquet"),
        "movies": pd.read_parquet(ROOT / "data/processed/movies.parquet"),
        "train": pd.read_parquet(ROOT / "data/processed/train.parquet"),
        "clusters": pd.read_parquet(ART / "user_clusters.parquet"),
        "portraits": pd.read_csv(ROOT / "reports/tables/cluster_portraits.csv"),
        "profiles": pd.read_parquet(ART / "genre_profiles.parquet"),
    }


data = load_assets(((ART / "evaluation.json").stat().st_mtime_ns, (ART / "rules.json").stat().st_mtime_ns))
users = data["users"].merge(data["clusters"][["user_id", "cluster"]], on="user_id", how="left", validate="one_to_one")
movies = data["movies"].set_index("movie_id", drop=False)
st.sidebar.markdown("## 🎬 CineScope")
st.sidebar.caption("Khám phá khán giả · Gợi ý có lý do")
age_group = st.sidebar.selectbox("Nhóm tuổi", ["Tất cả", *AGE_LABELS.values()])
portrait_names = {int(row.cluster): row["name"] for _, row in data["portraits"].iterrows()}
cluster_choice = st.sidebar.selectbox("Nhóm khán giả", ["Tất cả", *[f"Cụm {key}: {value}" for key, value in portrait_names.items()]])
genre = st.sidebar.selectbox("Thể loại", ["Tất cả", *sorted(data["profiles"].columns)])
top_k = st.sidebar.slider("Số phim gợi ý", 5, 15, 10)
group = users.copy()
if age_group != "Tất cả":
    group = group[group.age_group == age_group]
if cluster_choice != "Tất cả":
    cluster_id = int(cluster_choice.split(":")[0].split()[-1])
    group = group[group.cluster == cluster_id]
eligible_ids = sorted(set(group.user_id).intersection(data["histories"]))
allowed = set(data["rules"]["catalog"])
if genre != "Tất cả":
    allowed.intersection_update(movies[movies.genres.str.split("|").map(lambda values: genre in values)].movie_id)
scoped = data["train"][data["train"].user_id.isin(group.user_id) & data["train"].movie_id.isin(allowed)]
st.title("Hiểu khán giả. Tìm phim phù hợp.")
st.caption("MovieLens 1M · Các chỉ số theo bộ lọc nhóm, dùng lịch sử train; danh sách gợi ý dành riêng cho người được chọn.")
metrics = st.columns(5)
for column, label, value in zip(metrics, ["Khán giả trong phạm vi", "Phim có đánh giá", "Lượt đánh giá", "Đánh giá từ 4 sao", "Luật · toàn mô hình"],
                                [f"{scoped.user_id.nunique():,}", f"{scoped.movie_id.nunique():,}", f"{len(scoped):,}", f"{scoped.rating.ge(4).mean() * 100:.1f}%" if len(scoped) else "—", f"{len(data['rules']['rules']):,}"]):
    column.metric(label, value)
if not eligible_ids:
    st.info("Nhóm được chọn chưa có người dùng có lịch sử train. Hãy đổi bộ lọc.")
    st.stop()
mode = st.sidebar.radio("Cách gợi ý", ["Theo người dùng", "Chọn phim yêu thích"])
user = st.sidebar.selectbox("Người dùng", eligible_ids, format_func=lambda value: f"Người dùng {value}")
history = data["histories"][int(user)]
liked, seen = set(history["liked"]), set(history["seen"])
if mode == "Chọn phim yêu thích":
    chosen = st.sidebar.multiselect("Phim đã thích", data["rules"]["popularity"], default=sorted(liked.intersection(data["engine"].items))[:2], format_func=lambda value: movies.loc[value, "title"])
    liked, seen = set(chosen), set(chosen)
recommendations = data["engine"].recommend(liked, seen, k=top_k, allowed=allowed)
main_tab, evidence_tab = st.tabs(["Khám phá & gợi ý", "Kết quả kiểm chứng"])
with main_tab:
    st.subheader(f"Dành cho bạn · {len(recommendations)} phim")
    rows = []
    for index, item in enumerate(recommendations, 1):
        movie = movies.loc[item["movie_id"]]
        if item["rule"]:
            titles = [movies.loc[mid, "title"] for mid in item["rule"]["antecedent"]]
            reason = "Bạn thích " + " + ".join(titles)
        else:
            reason = "Phim phổ biến trong lịch sử train · gợi ý dự phòng"
        rows.append({"Hạng": index, "Phim": movie.title, "Thể loại": movie.genres.replace("|", " · "), "Lý do": reason})
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True, height=250)
    left, right = st.columns([1, 1])
    with left:
        st.subheader("Sở thích của các nhóm khán giả")
        profile_ids = data["profiles"].index.intersection(group.user_id)
        profiles = data["profiles"].loc[profile_ids]
        assignments = data["clusters"].set_index("user_id").cluster
        if not profiles.empty:
            means = profiles.assign(cluster=assignments.reindex(profile_ids)).groupby("cluster").mean()
            top_genres = means.mean().sort_values(ascending=False).head(8).index
            fig = px.imshow(means[top_genres] * 100, aspect="auto", color_continuous_scale="Blues", labels={"x": "Thể loại", "y": "Cụm", "color": "Tỷ trọng (%)"}, text_auto=".0f")
            fig.update_layout(height=255, margin=dict(l=5, r=5, t=5, b=5), coloraxis_showscale=False)
            fig.update_yaxes(tickmode="array", tickvals=list(means.index), ticktext=[f"Cụm {int(value)}" for value in means.index])
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Chưa đủ lịch sử thích để thể hiện chân dung cụm.")
    with right:
        st.subheader("Những phim có liên hệ sở thích")
        graph = data["graph"]
        positions = graph["display_positions"]
        nodes = [node for node in graph["display_nodes"] if node in allowed][:20]
        edges = [edge for edge in graph["edges"] if edge["source"] in nodes and edge["target"] in nodes][:60]
        edge_x, edge_y = [], []
        for edge in edges:
            a, b = positions[str(edge["source"])], positions[str(edge["target"])]
            edge_x.extend([a[0], b[0], None]); edge_y.extend([a[1], b[1], None])
        graph_fig = go.Figure(go.Scatter(x=edge_x, y=edge_y, mode="lines", line=dict(width=.7, color="#cbd5e1"), hoverinfo="skip"))
        graph_fig.add_trace(go.Scatter(x=[positions[str(node)][0] for node in nodes], y=[positions[str(node)][1] for node in nodes], mode="markers",
                                      marker=dict(size=13, color="#2563eb", line=dict(width=2, color="white")),
                                      text=[movies.loc[node, "title"] for node in nodes], hovertemplate="%{text}<extra></extra>"))
        graph_fig.update_layout(height=255, showlegend=False, margin=dict(l=5, r=5, t=5, b=5), xaxis=dict(visible=False), yaxis=dict(visible=False), plot_bgcolor="white")
        st.plotly_chart(graph_fig, use_container_width=True)
        st.caption("Đường nối thể hiện có luật giữa hai phim; chiều và độ đo nằm trong chi tiết luật.")
    with st.expander("Vì sao có gợi ý này?"):
        supported = [item for item in recommendations if item["rule"]]
        if supported:
            choice = st.selectbox("Xem giải thích cho phim", [item["movie_id"] for item in supported], format_func=lambda value: movies.loc[value, "title"])
            rule = next(item["rule"] for item in supported if item["movie_id"] == choice)
            st.write(" + ".join(movies.loc[mid, "title"] for mid in rule["antecedent"]) + " → " + " + ".join(movies.loc[mid, "title"] for mid in rule["consequent"]))
            st.json({key: round(rule[key], 4) for key in ["support", "confidence", "lift", "kulczynski", "ir"]})
            st.caption("Đây là quan hệ đồng sở thích, không chứng minh quan hệ nhân quả.")
        else:
            st.write("Chưa có luật phù hợp với lựa chọn này. Các phim hiện tại được xếp theo độ phổ biến từ dữ liệu train.")
with evidence_tab:
    evaluation = data["evaluation"]
    st.subheader("Đánh giá trên dữ liệu giữ riêng")
    st.dataframe(pd.DataFrame(evaluation["classification"]).round(4), hide_index=True, use_container_width=True)
    st.dataframe(pd.DataFrame(evaluation["recommendation"]).round(4), hide_index=True, use_container_width=True)
    st.dataframe(pd.DataFrame(evaluation["criteria"]), hide_index=True, use_container_width=True)
    st.caption("Cấu hình chọn bằng train/validation; test chỉ dùng đánh giá cuối. Phim chưa đánh giá vẫn là chưa biết.")
    with st.expander("Ước lượng thích một phim"):
        prediction_movie = st.selectbox("Phim cần dự đoán", [row["movie_id"] for row in recommendations] or data["rules"]["popularity"][:10], format_func=lambda value: movies.loc[value, "title"])
        if st.button("Dự đoán", key="predict"):
            import joblib
            bundle = joblib.load(ART / "classifiers.joblib")
            query = pd.DataFrame([{"user_id": user, "movie_id": prediction_movie, "timestamp": int(data["train"].timestamp.max()) + 1}])
            continuous, binary = bundle["builder"].transform(query)
            selected = bundle["selection"]["selected_model"]
            probability = bundle["models"][selected].predict_proba(binary if selected == "bernoulli_nb" else continuous)[0, 1]
            st.metric("Điểm mô hình cho nhãn thích", f"{probability * 100:.1f}%")
            st.caption("Điểm từ mô hình chưa hiệu chỉnh xác suất; không bảo đảm người dùng sẽ thích. Đặc trưng dùng lịch sử train đã đóng băng.")
st.sidebar.divider()
st.sidebar.caption("Nguồn: GroupLens · MovieLens 1M\nDự án học phần 004759 · PT10")
