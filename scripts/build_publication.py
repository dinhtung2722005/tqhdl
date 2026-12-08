"""Build document JSON and a readable report from recorded, unchanged experiment results."""
from pathlib import Path
import sys
import json
import html
from collections import defaultdict
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.project import load_config, write_json

ART, REPORTS, TABLES = ROOT / 'artifacts', ROOT / 'reports', ROOT / 'reports/tables'
def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))
def csv(name):
    return pd.read_csv(TABLES / f'{name}.csv')
def fmt(value, digits=4):
    if isinstance(value, (float, np.floating)):
        return f'{value:.{digits}f}'
    return str(value)


config = load_config()
evaluation = read_json(ART / 'evaluation.json')
preparation = read_json(ART / 'preparation.json')
rule_selection = read_json(ART / 'rule_selection.json')
class_selection = read_json(ART / 'classifier_selection.json')
cluster_selection = read_json(ART / 'cluster_selection.json')
eda = read_json(REPORTS / 'eda_summary.json')
info_path = ROOT / 'project_info.json'
info = read_json(info_path) if info_path.exists() else {'class': '', 'group': '', 'exam_date': '', 'members': []}
if not info_path.exists():
    write_json(info_path, info)
chosen = next(row for row in evaluation['classification'] if row['model'] == evaluation['classifier_selected'])
rec, popular = evaluation['recommendation']
rules = csv('association_rules')
five = rules.drop_duplicates('consequent_titles').head(5)
train = pd.read_parquet(ROOT / 'data/processed/train.parquet')
users = pd.read_parquet(ROOT / 'data/processed/users.parquet')
user_stats = train.groupby('user_id').rating.agg(['count', 'mean', 'std'])
user_stats['liked_rate'] = train.assign(liked=train.rating.ge(4)).groupby('user_id').liked.mean()
correlation = user_stats.corr(method='spearman')
correlation.to_csv(TABLES / 'train_user_stat_correlations.csv', encoding='utf-8-sig')
active_users = users[users.user_id.isin(train.user_id)]
contingency = pd.crosstab(active_users.gender, active_users.occupation)
chi2, pvalue, dof, expected = chi2_contingency(contingency)
dependency = pd.DataFrame([{'pair': 'gender_vs_occupation_active_train_users', 'chi2': chi2, 'p_value': pvalue, 'dof': dof,
                            'cramers_v': np.sqrt(chi2 / (contingency.to_numpy().sum() * min(np.array(contingency.shape) - 1))),
                            'expected_cells_below_5': int((expected < 5).sum()), 'users': len(active_users)}])
dependency.to_csv(TABLES / 'integration_dependency_checks.csv', index=False, encoding='utf-8-sig')
del train

pages = []
figure_numbers, table_numbers = defaultdict(int), defaultdict(int)
def add(chapter, title, paragraphs, table=None, images=None, code=None, kind='body'):
    page = {'kind': kind, 'chapter': chapter, 'title': title, 'paragraphs': paragraphs}
    if table is not None:
        frame = table.fillna('—')
        table_numbers[chapter] += 1
        page['table'] = {'caption': f'Bảng {chapter}.{table_numbers[chapter]}. {title}', 'columns': list(frame.columns),
                         'rows': [[fmt(value) for value in row] for row in frame.itertuples(index=False, name=None)]}
    page['images'] = []
    for file, caption in (images or []):
        if not (ROOT / file).is_file():
            raise FileNotFoundError(f'Required report image not ready: {file}')
        figure_numbers[chapter] += 1
        page['images'].append({'file': file, 'caption': f'Hình {chapter}.{figure_numbers[chapter]}. {caption}'})
    if code:
        page['code'] = code
    pages.append(page)


add(0, 'PHÂN TÍCH HÀNH VI XEM PHIM VÀ GỢI Ý DỰA TRÊN LUẬT KẾT HỢP', [
    'TRƯỜNG ĐẠI HỌC ĐIỆN LỰC — KHOA CÔNG NGHỆ THÔNG TIN',
    'BÁO CÁO CHUYÊN ĐỀ — PHÂN TÍCH VÀ TRỰC QUAN HÓA DỮ LIỆU',
    'HỌC PHẦN 004759 — ĐỀ TÀI PT10',
    f"Lớp: {info['class'] or '................................'}    Nhóm: {info['group'] or '................'}",
    'BẢN THAM KHẢO KỸ THUẬT CÓ HỖ TRỢ AI — nhóm kiểm chứng và hoàn thiện trước khi nộp.',
    'Dữ liệu: MovieLens 1M (GroupLens). Bản báo cáo cập nhật ngày 08/12/2026.',
    'Giảng viên hướng dẫn: ........................................................',
    'Sinh viên thực hiện / MSSV: xem bảng phân công ở Phụ lục C.'
], kind='cover')
add(0, 'TÓM TẮT DÀNH CHO NGƯỜI QUẢN LÝ', [
    f"Dự án khảo sát {eda['ratings']:,} đánh giá của {eda['users']:,} người dùng cho {eda['catalog_movies']:,} phim trong danh mục. Có {eda['unrated_catalog_movies']} phim chưa có đánh giá; chưa đánh giá không đồng nghĩa không thích.",
    f"Cấu hình khai phá chọn bằng validation tạo {rule_selection['rules']:,} luật trên {rule_selection['transactions']:,} giỏ người dùng train. Gợi ý có thể trình bày phim nào trong lịch sử đã kích hoạt luật, cùng support, confidence, lift, Kulczynski và IR.",
    f"Phân lớp logistic đạt ROC-AUC {chosen['roc_auc']:.4f}, F1 {chosen['f1']:.4f} với ngưỡng {chosen['threshold']:.2f} đã chọn trên validation. Kết quả chỉ áp dụng cho các đánh giá quan sát được trong thiết kế thời gian này.",
    f"K-means với {cluster_selection['k']} cụm có silhouette {cluster_selection['silhouette']:.4f}. Hai chân dung chính được đặt tên từ thể loại có tỷ trọng cao, không coi chúng là nhóm sở thích tuyệt đối hay ổn định vĩnh viễn.",
    f"Recall@10 của luật là {rec['recall_at_k']:.4f}; baseline phổ biến là {popular['recall_at_k']:.4f}. Tiêu chí vượt baseline chưa đạt. Đề xuất dùng luật để giải thích, giữ cơ chế phổ biến dự phòng và đánh giá trên một đợt dữ liệu mới trước khi triển khai thật.",
    'Báo cáo ghi rõ kết quả chưa đạt, giới hạn dữ liệu, phạm vi hỗ trợ AI và phần nhóm cần tự kiểm chứng theo mục 3.5 của hướng dẫn học phần.'
], kind='front')
add(0, 'MỤC LỤC', ['__TOC__'], kind='toc')
add(0, 'DANH MỤC HÌNH', ['__FIGURE_LIST__'], kind='figure_list')
add(0, 'DANH MỤC BẢNG', ['__TABLE_LIST__'], kind='table_list')

add(1, 'Chương 1. Hiểu nghiệp vụ — bối cảnh và câu hỏi', [
    'Người sử dụng kết quả là nhóm vận hành nội dung và phân tích của một dịch vụ xem phim giả định. Họ cần hiểu các sở thích đồng xuất hiện, mô tả nhóm khán giả và kiểm tra khả năng dự đoán một đánh giá tích cực. Đây là bài toán học thuật, chưa đo tác động kinh doanh trên người dùng thật.',
    'Đơn vị quan sát chính là một đánh giá người dùng–phim. Mỗi người dùng tạo một giỏ các phim được chấm từ 4 sao; giỏ này không thể hiện thứ tự xem hoặc việc mua phim. Các quan hệ được tìm thấy phản ánh đồng sở thích trong mẫu khảo sát.',
    'Mỗi phương pháp được gắn với câu hỏi cụ thể. Khai phá luật phục vụ giải thích gợi ý; phân cụm hỗ trợ mô tả khán giả; phân lớp hỗ trợ đánh giá tín hiệu dự đoán; đồ thị tóm tắt cấu trúc quan hệ giữa phim.'
], table=pd.DataFrame([
    ['Q1', 'Phim thường được thích cùng nhau?', 'Luật + Top-K', 'Support/lift, Recall@10'],
    ['Q2', 'Những nhóm khán giả nào?', 'Phân cụm', 'Silhouette + chân dung'],
    ['Q3', 'Dự đoán đánh giá ≥4 sao?', 'Phân lớp', 'AUC, F1, PR'],
    ['Q4', 'Phim trung tâm trong mạng?', 'Đồ thị luật', 'Bậc + PageRank'],
], columns=['Mã', 'Câu hỏi', 'Đầu ra', 'Đánh giá']))
add(1, '1.2. Quy trình CRISP-DM và tiêu chí thành công', [
    'CRISP-DM được chọn vì nối câu hỏi nghiệp vụ với dữ liệu, chuẩn bị, mô hình, đánh giá và triển khai. Các bước có thể lặp lại trên train/validation. Test được giữ riêng; không sửa ngưỡng sau khi xem kết quả test để biến một tiêu chí chưa đạt thành đạt.',
    'Các mục tiêu định lượng sau đã được ghi trong config.yaml trước đánh giá cuối. Chúng là mục tiêu do dự án đề xuất, không phải ngưỡng do giảng viên ấn định. Phân biệt tiêu chí chất lượng kết quả với yêu cầu kỹ thuật như tự cài và đối chiếu thư viện.',
    'Kiểm định chéo tiến dần theo nhóm timestamp tránh chia cùng thời điểm qua hai phía. Các fold có số nhóm thời gian gần nhau, nhưng dữ liệu đánh giá phân bố không đều theo lịch; không diễn giải chúng là các cửa sổ có cùng độ dài ngày.'
], table=pd.DataFrame([
    ['Phân lớp', 'ROC-AUC test ≥0,65', 'Tập test giữ riêng'],
    ['Giá trị dự đoán', 'AUC tăng ≥0,05 so baseline', 'Baseline hằng lớp phổ biến'],
    ['Luật', 'Ít nhất 5 luật được đánh giá', 'Lift, Kulczynski, IR'],
    ['Phân cụm', 'Silhouette >0', 'Cùng tập và biểu diễn'],
    ['Gợi ý', 'Recall@10 vượt phổ biến', 'Cùng ứng viên và loại phim đã biết'],
], columns=['Nhóm', 'Mục tiêu trước test', 'Cách kiểm tra']))

dictionary = csv('data_dictionary')[['table', 'column', 'storage', 'measurement_scale']]
add(2, 'Chương 2. Hiểu dữ liệu — nguồn và thang đo', [
    'MovieLens 1M do GroupLens phát hành [3], [8]. Ba bảng ratings.dat, users.dat và movies.dat liên kết qua UserID/MovieID. Dữ liệu được ưu tiên tải từ nguồn; khi nguồn lỗi chứng chỉ, dùng bản sao cố định theo commit nhưng bắt buộc khớp SHA-256 bản ZIP gốc trong danh mục TensorFlow Datasets.',
    'Manifest giữ URL tải thực tế và hash từng tệp. Không đổi tên tuổi thành tuổi chính xác hoặc coi nghề nghiệp, ID và mã vùng là biến liên tục. Thể loại là đa nhãn; tách thể loại chỉ trong các góc nhìn phù hợp, không nhân bản bảng đánh giá chính.'
], table=dictionary.rename(columns={'table': 'Bảng', 'column': 'Thuộc tính', 'storage': 'Lưu trữ', 'measurement_scale': 'Thang đo'}))
checks = csv('quality_checks')
selected_checks = checks[checks['check'].str.contains('missing_cells|duplicate_primary_key|duplicate_user_movie_pair|orphan|invalid_age|non_us_zip')][['check', 'count', 'severity']]
add(2, '2.2. Báo cáo sức khỏe dữ liệu gốc', [
    f"Audit ghi nhận {eda['missing_cells']} ô thiếu sau phân tích cú pháp, {eda['duplicate_rating_pairs']} cặp người dùng–phim trùng và không có lỗi khóa tham chiếu. Kiểm tra số dòng sau ghép đảm bảo mỗi đánh giá vẫn là một quan sát.",
    'Có 15 mã vùng không theo mẫu ZIP Mỹ. Đây là cảnh báo định dạng, chưa đủ căn cứ kết luận sai. Dữ liệu nhân khẩu tự khai không được kiểm chứng; không xóa các dòng này và không suy đoán vị trí địa lý từ mã bất thường.',
    'Các kiểm tra bao gồm miền điểm 1–5, mã tuổi/nghề/giới, timestamp, tên phim, thể loại, thiếu và trùng. Báo cáo này không khẳng định không còn mọi lỗi ngữ nghĩa; các tên phim nhập thủ công vẫn có thể có khác biệt cách viết.'
], table=selected_checks.rename(columns={'check': 'Kiểm tra', 'count': 'Số trường hợp', 'severity': 'Mức'}))
add(2, '2.3. Phân bố đánh giá và cách hiểu nhãn thích', [
    f"Có {eda['liked_count']:,} đánh giá từ 4 sao, tương đương {eda['liked_percent']:.2f}% số đánh giá quan sát. Điểm trung bình là {eda['rating_mean']:.3f}, trung vị {eda['rating_median']:.0f}; điểm sao có thứ bậc nên cần đọc trung bình cùng phân bố.",
    'Nhãn thích được xác định từ điểm gốc, không từ điểm đã chuẩn hóa. Điểm 1–3 được gộp thành nhãn không thích theo định nghĩa của đề tài; điều này không có nghĩa mọi người chấm 3 sao đều ghét phim. Những cặp không có đánh giá vẫn chưa biết.',
    'Phân bố toàn bộ chỉ phục vụ khám phá D2. Tỷ lệ lớp của từng tập được báo cáo riêng sau khi chia; không đưa tỷ lệ toàn bộ vào đặc trưng hoặc giả định lớp test có tỷ lệ giống train.'
], images=[('reports/figures/01_rating_distribution.png', 'Phân bố điểm; mẫu số là các đánh giá quan sát được.')])
add(2, '2.4. Mức hoạt động người dùng và độ phổ biến phim', [
    f"Mỗi người dùng có từ {eda['min_ratings_per_user']} đến {eda['max_ratings_per_user']:,} đánh giá trong bộ gốc. Danh mục có {eda['unrated_catalog_movies']} phim chưa được đánh giá; thống kê lượt/phim giữ các phim này với số lượt bằng 0.",
    f"Mật độ đánh giá quan sát trên toàn danh mục là {eda['observed_density_percent']:.3f}%. Tính thưa và mức hoạt động khác nhau là lý do cần báo cáo độ bao phủ, xử lý người dùng mới và tránh chỉ dựa vào confidence của phim phổ biến. Các phân bố không chứng minh quan hệ nhân quả."
], images=[('reports/figures/02_user_activity.png', 'Số đánh giá mỗi người dùng.'), ('reports/figures/03_movie_activity.png', 'Số đánh giá mỗi phim trong danh mục, gồm phim chưa được đánh giá.')])
add(2, '2.5. Sở thích theo thể loại và nhóm tuổi', [
    'Mỗi ô heatmap là tỷ lệ điểm ≥4 trong các đánh giá của thể loại–nhóm tuổi tương ứng. Nhóm tuổi lấy từ mã nguồn; số mẫu mỗi ô được lưu trong genre_age_statistics.csv để tránh diễn giải tỷ lệ cao từ nhóm rất nhỏ.',
    'Một phim đa thể loại đóng góp đánh giá cho từng thể loại của nó trong góc nhìn này. Vì vậy tổng số mẫu qua các thể loại vượt số đánh giá; không cộng các ô để suy ra tổng người dùng hay tổng đánh giá.',
    'Khác biệt quan sát có thể chịu ảnh hưởng cách chọn phim và mức hoạt động. Heatmap mô tả mẫu MovieLens lịch sử, không đại diện tất cả khán giả và không xác định sở thích của một cá nhân chỉ từ tuổi.'
], images=[('reports/figures/05_genre_age_heatmap.png', 'Tỷ lệ thích (%) theo thể loại và mã nhóm tuổi; số mẫu nằm trong bảng CSV đi kèm.')])

add(3, 'Chương 3. Chuẩn bị dữ liệu — tích hợp và kiểm soát chất lượng', [
    f"Ghép ratings với users và movies bằng quan hệ nhiều–một, giữ {preparation['integrated_rows']:,} đánh giá. Không loại dòng và không điền giá trị thiếu vào dữ liệu gốc. Bảng tích hợp lưu nhãn liked, nhóm tuổi và năm phát hành; các tệp gốc giữ nguyên hash.",
    'Các kiểm tra dư thừa được thực hiện trên thống kê người dùng train. Tương quan Spearman giữa số lượt, điểm trung bình, độ lệch chuẩn và tỷ lệ thích giúp nhận diện thông tin gần nhau. Kiểm định χ² giới–nghề dùng một dòng/người dùng hoạt động, không nhân trọng số theo số đánh giá.',
    f"χ²={chi2:.2f}, df={dof}; Cramér V={dependency.iloc[0].cramers_v:.3f}; {int((expected < 5).sum())} ô có tần số kỳ vọng dưới 5. Đây là kiểm tra mô tả quan hệ, không phải căn cứ tự động loại thuộc tính hay khẳng định nhân quả."
], table=pd.DataFrame([
    ['Đánh giá trước/sau ghép', f"{preparation['raw_rows']:,} / {preparation['integrated_rows']:,}"],
    ['Dòng bị loại', '0'], ['Ô gốc được điền', '0'], ['Mã vùng cảnh báo giữ lại', '15'],
    ['Nguồn kiểm tra tương quan', 'train_user_stat_correlations.csv'],
], columns=['Kiểm soát', 'Kết quả']))
split = csv('split_summary')
split_table = split[['split', 'rows', 'percent', 'users', 'movies']].rename(columns={'split': 'Tập', 'rows': 'Đánh giá', 'percent': 'Tỷ lệ (%)', 'users': 'Người dùng', 'movies': 'Phim'})
add(3, '3.2. Chia theo thời gian và ranh giới thông tin', [
    'Sắp xếp theo timestamp, dùng mốc gần 70% và 85% để chia toàn cục. Mọi bản ghi cùng timestamp đi cùng phía của mốc. Tỷ lệ thực tế có thể lệch nhẹ mục tiêu; số dòng và thời điểm cực trị được lưu trong split_summary.csv.',
    'Trong train, đặc trưng của một hàng chỉ dùng các nhóm timestamp nhỏ hơn thời điểm của hàng đó. Các đánh giá cùng lúc không nhìn thấy nhau. Trong validation và test, đóng băng thống kê từ train, không cập nhật bằng nhãn của các hàng đánh giá.',
    'Mã hóa và chuẩn hóa được fit lại trong từng fold huấn luyện. Đặc trưng người dùng/phim mới có cờ nhận diện và prior cố định: điểm 3,5, tỷ lệ thích 0,5, số lượt 0. Các giá trị này được định nghĩa trước, không tính từ test.'
], table=split_table)
imputation = csv('missingness_simulation')[['method', 'mae', 'masked_rows']]
add(3, '3.3. Chuẩn hóa điểm và thí nghiệm thiếu có kiểm soát', [
    'Điểm chuẩn hóa theo người dùng: z=(rating−mean_user)/std_user. Thống kê lấy từ train; độ lệch chuẩn thiếu hoặc bằng 0 được thay mẫu số 1. Giữ điểm gốc để tạo nhãn và giỏ phim thích; cột z phục vụ phân tích riêng, không thay đổi định nghĩa thích.',
    'Do dữ liệu gốc không có thiếu, dự án thực hiện một thí nghiệm riêng: che ngẫu nhiên 5% điểm trong train, cố định seed 42, so sánh điền bằng trung bình toàn cục với trung bình người dùng có fallback. Mỗi phương pháp chỉ tính thống kê trên phần không bị che.',
    'Đây là mô phỏng, không phải báo cáo dữ liệu gốc có thiếu. MAE đo khả năng khôi phục phần che; nhóm vẫn cần xác nhận với giảng viên việc thí nghiệm này có đáp ứng yêu cầu so sánh xử lý thiếu của học phần hay không.'
], table=imputation.rename(columns={'method': 'Phương pháp', 'mae': 'MAE', 'masked_rows': 'Điểm che trong train'}))
add(3, '3.4. Ma trận thưa và giảm chiều SVD', [
    f"Ma trận train có kích thước {preparation['svd_matrix_shape'][0]}×{preparation['svd_matrix_shape'][1]}, gồm {preparation['svd_nonzero']:,} tương tác tích cực. Giá trị 1 biểu thị đã chấm từ 4 sao; ô 0 là chưa quan sát tương tác tích cực, không được diễn giải thành nhãn không thích.",
    f"TruncatedSVD được fit trên train với seed 42. {preparation['svd_max_components']} thành phần giữ {preparation['svd_explained_variance'] * 100:.2f}% phương sai. Các mức 8/16/32/64 là tổng tích lũy theo cùng một phép phân rã 64 chiều, không phải bốn lần tối ưu độc lập.",
    'SVD phục vụ đánh giá giảm chiều và biểu diễn người dùng [5]. Mô hình phân lớp hiện dùng đặc trưng lịch sử cùng metadata để giữ cách giải thích rõ; không tuyên bố SVD đã cải thiện phân lớp khi chưa thực nghiệm so sánh điều đó.'
], images=[('reports/figures/08_svd_variance.png', 'Thông tin giữ lại khi giảm chiều ma trận thích trong train.')])

levels = csv('apriori_levels')
add(4, 'Chương 4. Khai phá luật — giao dịch và Apriori', [
    f"Tập giao dịch gồm {rule_selection['transactions']:,} người dùng có đánh giá trong train, kể cả {rule_selection['empty_baskets']} giỏ rỗng sau lọc. Mỗi giỏ là tập phim được chấm ≥4, không lặp mục. Mẫu số support luôn là toàn bộ người dùng train.",
    f"Để kiểm soát chi phí, giới hạn {rule_selection['retained_movies']} phim có nhiều lượt thích nhất trong train và độ dài tập mục {rule_selection['max_length']}. Giữ {rule_selection['retained_positive_interactions']:,}/{rule_selection['all_train_positive_interactions']:,} tương tác tích cực. Giới hạn này làm giảm khả năng gợi ý phim đuôi dài và phải nêu khi đánh giá.",
    'Apriori dùng tính chất mọi tập con của tập phổ biến đều phổ biến để tỉa ứng viên [4]. Danh sách người dùng của từng tập được lưu bằng bitset; phép giao và đếm bit là cách tính support, vẫn sinh và tỉa theo Apriori. Kết quả được đối chiếu thư viện trên cùng dữ liệu và mẫu số.'
], table=levels.rename(columns={'length': 'Độ dài', 'candidates': 'Ứng viên', 'frequent': 'Phổ biến', 'seconds': 'Thời gian (s)'}))
add(4, '4.2. Khảo sát và chọn ngưỡng bằng validation', [
    f"Khảo sát support 0,04/0,06/0,08, confidence 0,45/0,60, lift tối thiểu 1,05. Chọn support={rule_selection['support']}, confidence={rule_selection['confidence']} bằng Recall@10 validation; nếu hòa, ưu tiên precision rồi ít luật hơn. Test chưa được đọc khi lựa chọn.",
    f"Cấu hình chọn có {rule_selection['frequent_itemsets']:,} tập mục và {rule_selection['rules']:,} luật. Mọi tập mục và số đếm khớp mlxtend FP-growth trên toàn bộ giao dịch đã lọc; kiểm thử nhỏ còn đối chiếu trực tiếp mlxtend Apriori.",
    'Đường số luật giúp giải thích tác động của ngưỡng; thời gian trong CSV là thời gian khai phá, không gồm toàn bộ đánh giá gợi ý. Không suy ra thuật toán nhanh hơn mọi thư viện từ một lần chạy trên máy này.'
], images=[('reports/figures/09_rule_threshold_survey.png', 'Ảnh hưởng của ngưỡng và Recall@10 validation; lựa chọn không dựa vào test.')])
add(4, '4.3. Độ đo chất lượng và độ phổ biến', [
    'Với a là số giỏ chứa A, b chứa B, c chứa cả A và B, N là số giỏ: support=c/N; confidence=c/a; lift=(c/a)/(b/N); Kulczynski=0,5×(c/a+c/b); IR=|a−b|/(a+b−c). Các số đếm được kiểm tra hợp lệ trước phép chia.',
    'Confidence cao có thể xuất hiện khi B vốn rất phổ biến. Lift so với nền độc lập, Kulczynski xem hai chiều và IR chỉ ra chênh lệch tần suất hai phía. Báo cáo xem chúng cùng số đếm, không coi một ngưỡng đơn lẻ là bằng chứng nhân quả.',
    'Tập luật vẫn có thiên lệch do người dùng tự chọn phim để đánh giá và do giới hạn 120 phim. Các luật nhiều phim ở vế trái vẫn dùng để gợi ý, nhưng không được tùy tiện chuyển thành nhiều cạnh đôi trong đồ thị.'
], images=[('reports/figures/10_rule_quality.png', 'Support–confidence và lift của các luật đạt ngưỡng.')])
rule_paragraphs = []
for index, row in enumerate(five.itertuples(), 1):
    rule_paragraphs.append(f"Luật {index}: {row.antecedent_titles} → {row.consequent_titles}. Trong {row.antecedent_count:,} giỏ có đủ vế trái, {row.joint_count:,} giỏ cũng chứa phim vế phải: confidence={row.confidence * 100:.1f}%. Support={row.support:.3f}; lift={row.lift:.3f}; Kulczynski={row.kulczynski:.3f}; IR={row.ir:.3f}. Tỷ lệ thích vế phải trong nhóm khớp luật cao gấp {row.lift:.2f} lần tỷ lệ nền. Chỉ đưa phim này vào ứng viên khi người dùng chưa đánh giá phim đó.")
rule_paragraphs.append('Các luật có vế phải khác nhau và minh họa quan hệ trong tập train. Confidence là tỷ lệ quan sát của nhóm giao dịch, chưa phải xác suất đã hiệu chỉnh cho một cá nhân. IR cho biết chênh lệch độ phổ biến giữa hai vế; cần đọc cùng lift và Kulczynski.')
add(4, '4.4. Năm luật tiêu biểu và cơ chế giải thích', rule_paragraphs)

add(4, '4.5. Từ luật kết hợp đến danh sách gợi ý', [
    'Gọi H là tập phim người dùng đã thích và V là toàn bộ phim đã đánh giá. Luật A→B được kích hoạt khi A là tập con của H. Chỉ giữ phim thuộc B nhưng không thuộc V và có trong danh mục ứng viên; khi lọc thể loại, phim còn phải thỏa bộ lọc đó.',
    'Hàm xếp hạng trong mã nguồn: score(A→B) = confidence × log₂(max(lift, 1)) × √support. Đây là quy tắc kết hợp được dự án ấn định cho thực nghiệm, không phải một công thức tối ưu đã được chứng minh. Nếu nhiều luật cùng gợi ý một phim, lấy điểm lớn nhất và giữ luật đó làm lời giải thích; hòa điểm được sắp theo MovieID.',
    'Lấy tối đa K phim có điểm cao nhất. Nếu chưa đủ K, bổ sung từ danh sách phim phổ biến của train, tiếp tục loại phim đã đánh giá và phim trùng. Cơ chế này tạo một danh sách kết hợp luật và fallback, vì vậy số lượng luật lớn không đồng nghĩa mọi vị trí trong Top-K đều do luật tạo ra.',
    f"Trong lần đánh giá test, {rec['rule_slot_fraction'] * 100:.2f}% vị trí thực trả về có nguồn từ luật; phần còn lại từ fallback. Độ bao phủ danh mục của cả hai phương pháp là {rec['catalog_coverage'] * 100:.2f}%. Giới hạn 120 phim ở bước khai phá khiến kết quả tập trung vào phim quen thuộc; đây là một giới hạn của thiết kế, chưa phải bằng chứng về nguyên nhân duy nhất khiến Recall@10 không cải thiện.",
    'Ví dụ thao tác: chọn các phim ở vế trái của một luật trong mục 4.4, kiểm tra phim vế phải xuất hiện trong tập ứng viên và mở phần giải thích. Thứ hạng thực tế còn phụ thuộc các luật khác, phim đã đánh giá, bộ lọc và K; ví dụ này là hướng dẫn kiểm tra, không gán một thứ hạng chưa được đo.'
])

cv = csv('classification_cv_summary')
add(5, 'Chương 5. Phân lớp — phương pháp và thiết kế thực nghiệm', [
    'Đơn vị mẫu là một đánh giá quan sát; nhãn 1 nếu điểm ≥4, ngược lại 0. Bernoulli Naïve Bayes viết từ đầu dùng đặc trưng nhị phân; logistic dùng cùng nhóm thông tin với đặc trưng số chuẩn hóa. Baseline luôn dự đoán lớp phổ biến trong train.',
    'Thông tin gồm metadata người dùng/phim và lịch sử: số lượt, điểm trung bình, tỷ lệ thích, độ lệch chuẩn của người dùng/phim, năm phát hành và cờ chưa có lịch sử. Các lịch sử train loại trừ hàng hiện tại và mọi hàng cùng timestamp.',
    f"Chọn tham số bằng {class_selection['cv_folds']} fold thời gian trên train, theo AUC trung bình. Naïve Bayes tự cài và thư viện chênh xác suất tối đa {class_selection['nb_max_probability_difference']:.2e} trên validation. Đây là đối chiếu tính đúng cài đặt, không phải bằng chứng đáp ứng yêu cầu nhóm tự viết khi có hỗ trợ AI."
], table=cv.rename(columns={'model': 'Mô hình', 'parameter': 'Tham số', 'mean_auc': 'AUC CV', 'mean_f1': 'F1 CV'}))
metrics = pd.DataFrame(evaluation['classification'])[['model', 'threshold', 'precision', 'recall', 'f1', 'roc_auc']]
add(5, '5.2. Kết quả phân lớp trên test giữ riêng', [
    f"Logistic được chọn bằng CV; ngưỡng {chosen['threshold']:.2f} được chốt bằng F1 validation. Trên {evaluation['test_rows']:,} dòng test, precision={chosen['precision']:.4f}, recall={chosen['recall']:.4f}, F1={chosen['f1']:.4f}, ROC-AUC={chosen['roc_auc']:.4f}.",
    'Bảng báo cáo các mô hình đã chốt, không dùng bảng này để chọn lại tham số. Ngưỡng thiên về recall làm tăng số gợi ý tích cực sai; tùy chi phí nghiệp vụ, thay đổi ngưỡng phải được kiểm tra trên một tập đánh giá mới.'
], table=metrics.rename(columns={'model': 'Mô hình', 'threshold': 'Ngưỡng', 'precision': 'Precision', 'recall': 'Recall', 'f1': 'F1', 'roc_auc': 'AUC'}), images=[('reports/figures/15_confusion_matrix.png', 'Ma trận nhầm lẫn; trục thực tế và dự đoán được ghi rõ.')])
add(5, '5.3. ROC, PR và ý nghĩa của mô hình cơ sở', [
    'ROC đánh giá khả năng xếp hạng qua các ngưỡng; PR thể hiện đánh đổi precision–recall cho lớp thích. Average precision trong CSV đi cùng PR; không thay thế bằng accuracy khi đánh giá nhãn có tỷ lệ khác nhau.',
    'Baseline lớp phổ biến có thể có F1 tương đối cao dù không xếp hạng được các mẫu: AUC của điểm hằng là 0,5. Vì vậy phải xem nhiều độ đo, cùng định nghĩa lớp dương và cùng tập dữ liệu, thay vì kết luận chỉ từ một chỉ số.',
    'Dữ liệu chỉ có nhãn ở những phim người dùng đã chọn đánh giá. Kết quả này chưa đo khả năng dự đoán mọi phim chưa xem; cũng chưa kiểm tra hiệu quả của một hệ thống gợi ý trực tuyến.'
], images=[('reports/figures/16_roc_pr.png', 'ROC và PR của các mô hình trên cùng tập test.')])
error_groups = csv('classification_error_groups').set_index('group')
error_examples = csv('classification_error_examples')
example = error_examples.iloc[0]
add(5, '5.4. Phân tích lỗi và giải thích đặc trưng', [
    f"Nhóm người dùng mới có {int(error_groups.loc['new_user', 'rows']):,} đánh giá, F1={error_groups.loc['new_user', 'f1']:.4f}; nhóm cặp người dùng/phim đã biết có {int(error_groups.loc['known_user_and_movie', 'rows']):,} đánh giá, F1={error_groups.loc['known_user_and_movie', 'f1']:.4f}. F1 nhóm người dùng mới cao hơn trong lần đo này không chứng minh cold-start dễ hơn: tỷ lệ lớp và độ khó các nhóm có thể khác nhau.",
    f"Ví dụ false positive: người dùng {int(example.user_id)}, phim {int(example.movie_id)}, điểm gốc {int(example.rating)}, mô hình cho điểm dự đoán thích {example.probability:.4f}; với ngưỡng {chosen['threshold']:.2f}, hàng này bị dự đoán là thích. Toàn bộ test có {evaluation['confusion_matrix'][0][1]:,} false positive và {evaluation['confusion_matrix'][1][0]:,} false negative.",
    'Hệ số logistic phản ánh mô hình trong biểu diễn hiện tại, không phải tác động nhân quả của một thuộc tính. Các đặc trưng lịch sử có thể tương quan; dấu và độ lớn hệ số cần đọc cùng chuẩn hóa và mã hóa.',
    'Ví dụ sai được lưu trong classification_error_examples.csv, kèm nhãn, dự đoán và điểm. Sau khi xem test, các phát hiện lỗi chỉ phục vụ giới hạn/hướng phát triển; không chỉnh ngưỡng rồi báo lại cùng test như một kết quả độc lập.'
], table=csv('classification_error_groups').rename(columns={'group': 'Nhóm', 'rows': 'Số mẫu', 'f1': 'F1', 'error_rate': 'Tỷ lệ lỗi'}), images=[('reports/figures/18_logistic_coefficients.png', 'Các hệ số có trị tuyệt đối lớn trong logistic.')])

add(5, '5.5. Nguyên lý mô hình và ý nghĩa đánh giá', [
    'Bernoulli Naïve Bayes giả định các đặc trưng nhị phân độc lập có điều kiện theo lớp [5]. Với n_c mẫu lớp c và n_jc mẫu có đặc trưng j bằng 1, ước lượng có làm trơn là θ_jc=(n_jc+α)/(n_c+2α). Prior lớp lấy từ tần suất lớp của phần huấn luyện.',
    'Điểm log của lớp: log P(c) + tổng theo j của [x_j log θ_jc + (1−x_j) log(1−θ_jc)]. Tính cả sự có mặt và vắng mặt của đặc trưng. Mã dùng logsumexp để chuẩn hóa các điểm thành xác suất mà giảm rủi ro tràn/thiếu số; alpha phải dương và đầu vào được kiểm tra chỉ chứa 0/1.',
    f"Logistic Regression dùng p(y=1|x)=1/(1+exp(−(wᵀx+b))) với regularization L2 và C={class_selection['parameters']['logistic']:g}. Mô hình này thuộc họ tuyến tính phân biệt, khác họ xác suất sinh của Naïve Bayes. Dữ liệu số được chuẩn hóa và biến định danh được mã hóa trên train; các ngưỡng tạo đặc trưng nhị phân của NB cũng được học trong phần train tương ứng.",
    'Precision=TP/(TP+FP), recall=TP/(TP+FN), F1=2×precision×recall/(precision+recall). ROC-AUC đánh giá thứ hạng qua các ngưỡng; F1 phụ thuộc ngưỡng đã chọn. Các công thức và API đánh giá được đối chiếu tài liệu scikit-learn [5].',
    f"Ngưỡng logistic {chosen['threshold']:.2f} cho recall {chosen['recall'] * 100:.2f}% nhưng precision chỉ {chosen['precision'] * 100:.2f}%. Kết quả phù hợp một bản thử nghiệm ưu tiên thu hồi nhiều đánh giá tích cực; muốn giảm gợi ý sai cần chốt chi phí lỗi và thiết kế đánh giá mới, thay vì tự sửa ngưỡng sau khi đọc test."
])

add(6, 'Chương 6. Phân cụm — biểu diễn và chọn số cụm', [
    'Hồ sơ người dùng được tính từ các phim đã thích trong train. Mỗi phim phân bổ trọng số đều cho các thể loại của nó; vector sau cùng có tổng bằng 1. Chỉ phân cụm người có ít nhất 5 phim thích, báo cáo riêng người chưa đủ lịch sử.',
    f"Có {cluster_selection['users']:,} người dùng đủ điều kiện; loại khỏi phân cụm {cluster_selection['excluded_train_users_fewer_than_5_likes']} người dùng train chưa đủ 5 phim thích. StandardScaler được fit trên chính các hồ sơ train này.",
    f"So sánh K-means và phân cấp Ward ở k=2…6, cùng dữ liệu và mẫu silhouette cố định tối đa {cluster_selection['silhouette_sample']} người. Chọn {cluster_selection['algorithm']}, k={cluster_selection['k']} theo silhouette cao nhất; elbow giúp xem mức giảm inertia, không coi điểm khuỷu là quy tắc tuyệt đối."
], images=[('reports/figures/11_cluster_selection.png', 'Elbow và silhouette trên cùng tập hồ sơ người dùng train.')])
add(6, '6.2. Chân dung các nhóm khán giả', [
    'Cụm 0 có 1.648 người dùng, nổi bật Action / Drama / Comedy; cụm 1 có 3.159 người dùng, nổi bật Drama / Comedy / Thriller. Tỷ trọng thể loại cao nhất tương ứng là 16,86% và 28,91%. Tên cụm lấy từ hai thể loại đứng đầu, là nhãn mô tả trung bình và không đồng nghĩa mọi thành viên đều chỉ thích các thể loại đó.',
    'Với cụm thiên Action / Drama, có thể thử một bộ sưu tập phim hành động gắn với luật đồng sở thích; với cụm Drama / Comedy, có thể thử bộ lọc thiên nội dung tâm lý/hài. Đây là đề xuất thử nghiệm từ chân dung, chưa phải kết quả đo hiệu quả chiến dịch.',
    f"Silhouette {cluster_selection['silhouette']:.4f} cho thấy sự phân tách có giới hạn. Có thể dùng chân dung để thiết kế bộ lọc nội dung thử nghiệm, nhưng chưa đủ để chia chiến dịch cứng hoặc suy đoán đặc điểm cá nhân ngoài dữ liệu.",
    'Bảng quy mô và tỷ trọng giúp tránh đọc màu heatmap mà bỏ qua số người. Dashboard có thể lọc tuổi/cụm để xem lại phạm vi; người dùng thiếu lịch sử không bị gán một nhãn cụm giả.'
], table=csv('cluster_portraits')[['cluster', 'users', 'name', 'top_share']].rename(columns={'cluster': 'Cụm', 'users': 'Người dùng', 'name': 'Nhãn mô tả', 'top_share': 'Tỷ trọng thể loại đầu'}), images=[('reports/figures/12_cluster_portraits.png', 'Tỷ trọng thể loại trung bình trong từng cụm (%).')])
add(6, '6.3. Trực quan hóa cụm và giới hạn phép chiếu', [
    'PCA hai chiều chỉ dùng để minh họa vị trí các hồ sơ sau chuẩn hóa. Thuật toán phân cụm và silhouette được tính trên toàn bộ không gian đặc trưng thể loại, không tính lại trên hai tọa độ hiển thị.',
    'Điểm chồng lấp trong hình không đủ kết luận phân cụm sai; ngược lại, hai đám tách biệt trên một hình cũng không chứng minh kết quả hữu ích. Cần kết hợp silhouette, quy mô, hồ sơ thể loại và câu hỏi nghiệp vụ.',
    'Hướng phát triển gồm kiểm tra độ ổn định theo seed và giai đoạn thời gian, thử thêm thuật toán cho hình dạng khác. Những hướng đó chưa được thực nghiệm trong bản hiện tại nên không được trình bày như kết quả đã đạt.'
], images=[('reports/figures/13_cluster_projection.png', 'Phép chiếu PCA phục vụ minh họa; không phải không gian dùng tính silhouette.')])
graph = read_json(ART / 'movie_graph.json')
add(6, '6.4. Đồ thị phim và phim trung tâm', [
    f"Mỗi nút là phim, cạnh có hướng A→B khi có luật đơn A→B đạt ngưỡng; trọng số là lift. Mạng đầy đủ có {len(graph['nodes'])} nút và {len(graph['edges'])} cạnh. Luật có nhiều phim ở vế trái vẫn tồn tại trong hệ gợi ý, nhưng không được chuyển sai thành cạnh đôi.",
    'Tính bậc vào/ra và PageRank có trọng số trên mạng đầy đủ. Hình chỉ hiển thị tối đa 35 phim và 100 cạnh để đọc được; độ trung tâm không được tính lại trên mạng con rồi báo như kết quả đầy đủ.',
    'Ba phim đứng đầu PageRank là The Empire Strikes Back (0,2345), A New Hope (0,2063) và Raiders of the Lost Ark (0,1607). Hai phim Star Wars đứng đầu gợi ý một cấu trúc liên kết tập trung quanh các phim cùng thương hiệu trong bộ luật này; cần đọc cùng tần suất và ngưỡng lọc.',
    'PageRank cao mô tả vị trí liên kết trong mạng đã xây dựng, không đo chất lượng hay doanh thu phim. Giới hạn top 120 phim và các ngưỡng ảnh hưởng trực tiếp đến cấu trúc mạng.'
], table=csv('movie_centrality').head(5)[['movie_id', 'title', 'pagerank']].rename(columns={'movie_id': 'ID', 'title': 'Phim', 'pagerank': 'PageRank'}), images=[('reports/figures/14_movie_network.png', 'Mạng con hiển thị; nhãn là MovieID, tên đầy đủ trong bảng centrality.')])

add(7, 'Chương 7. Triển khai — dashboard và thao tác demo', [
    'Dashboard CineScope có 5 KPI, bộ lọc tuổi/cụm/thể loại, danh sách Top-K có giải thích, chân dung cụm và mạng phim. Một màn hình chính phục vụ khám phá; tab kiểm chứng chứa kết quả mô hình và tiêu chí thành công.',
    'KPI phụ thuộc bộ lọc nhóm và lịch sử train; số luật toàn mô hình được ghi nhãn riêng. Người dùng được chọn chỉ quyết định danh sách gợi ý. Chế độ chọn phim thủ công dùng những phim đó làm lịch sử thích, không giả định biết các phim khác đã xem.',
    'Ảnh dưới được chụp từ dashboard chạy thực tế bằng Edge headless; kiểm thử thay nhóm tuổi, thể loại và chế độ gợi ý không phát sinh lỗi ứng dụng.'
], images=[('demo/01_dashboard_overview.png', 'Màn hình thực tế của dashboard tại độ phân giải 1600×1050.')])
add(7, '7.2. Đánh giá danh sách gợi ý theo thời gian', [
    'Phần mở rộng dùng lịch sử train để gợi ý và kiểm tra các phim được chấm ≥4 trong test, chưa có trong lịch sử đầu vào và thuộc danh mục train. Mọi phương pháp dùng cùng tập ứng viên; loại tất cả phim đã đánh giá, kể cả chấm thấp.',
    f"Có {rec['eligible_users']:,} người dùng đủ điều kiện, {rec['users_without_relevant']} người không có phim liên quan đủ điều kiện, {rec['cold_users']} người dùng chưa có lịch sử train và {rec['outside_catalog_positives']} tương tác tích cực ngoài danh mục train. Precision@10 chia cho 10; Recall@10 chia cho số phim liên quan của từng người, sau đó lấy trung bình người dùng.",
    f"Luật đạt Recall@10={rec['recall_at_k']:.5f}; phổ biến đạt {popular['recall_at_k']:.5f}. Mục tiêu vượt baseline chưa đạt. {rec['rule_slot_fraction'] * 100:.1f}% vị trí gợi ý đến từ luật, phần còn lại từ fallback. Không chỉnh lại cấu hình bằng test; relevance chưa quan sát vẫn là chưa biết."
], images=[('reports/figures/17_recommendation_comparison.png', 'So sánh luật và phổ biến trên cùng ứng viên và tập người dùng đủ điều kiện.')])
criteria = pd.DataFrame(evaluation['criteria'])
criteria['passed'] = criteria.passed.map({True: 'Đạt', False: 'Chưa đạt'})
add(7, '7.3. Đối chiếu mục tiêu, khuyến nghị và hạn chế', [
    'Đối chiếu mục tiêu phải giữ cả dòng chưa đạt. Các kết quả được tái lập bằng script và kiểm tra checksum; điều đó không tự chứng minh tác động kinh doanh hay mức độ đáp ứng yêu cầu tự lập trình của sinh viên.',
    'Nhóm vận hành nội dung có thể dùng luật để giải thích đề xuất; đội phân tích cần duy trì baseline phổ biến, báo cáo độ bao phủ và thu thập một đợt đánh giá độc lập trước thử nghiệm cải tiến. Chưa có căn cứ cam kết tăng tỷ lệ xem hoặc giữ chân người dùng.',
    'Hạn chế chính: dữ liệu lịch sử tự chọn đánh giá, metadata tự khai, cold-start, 120 phim trong khai phá luật, nhãn nhị phân hóa điểm, phân cụm tách chưa rõ và chưa có đánh giá trực tuyến. Quyết định cải tiến cần một tập đánh giá mới, không khai thác lại test hiện tại.'
], table=criteria.rename(columns={'criterion': 'Tiêu chí', 'target': 'Mục tiêu', 'actual': 'Kết quả', 'passed': 'Đánh giá'}))
add(8, 'Chương 8. Kết luận và hướng phát triển', [
    'Bản kỹ thuật đã triển khai quy trình từ dữ liệu gốc đến phân tích, mô hình, dashboard và tài liệu. Các phương pháp được nối với câu hỏi nghiệp vụ; raw files giữ nguyên, phép ghép không nhân dòng và thống kê được truy vết theo cấu hình.',
    f"Các kết quả chính gồm {rule_selection['rules']:,} luật được đánh giá, logistic AUC={chosen['roc_auc']:.4f}, F1={chosen['f1']:.4f}, {cluster_selection['k']} cụm khán giả và đồ thị {len(graph['nodes'])} phim. Gợi ý bằng luật chưa vượt baseline theo Recall@10; giá trị hiện tại nằm ở khả năng giải thích cùng cơ chế dự phòng.",
    'Hướng phát triển là đánh giá ổn định phân cụm, mở rộng phim đuôi dài, kết hợp nội dung hoặc tín hiệu cộng tác, hiệu chỉnh điểm mô hình và thu thập dữ liệu đánh giá mới. Mỗi cải tiến cần thiết kế thực nghiệm mới, kèm baseline và báo cáo phạm vi áp dụng.',
    'Trước khi nộp, nhóm cần tự kiểm chứng và hoàn thiện diễn giải, phần tự lập trình theo mục 3.5, thông tin thành viên, phân công và chữ ký. Báo cáo này công khai việc hỗ trợ AI, không được xem là chứng nhận nhóm đã tự thực hiện mọi phần.'
])

add(9, 'TÀI LIỆU THAM KHẢO', [
    '[1] S. Russell, P. Norvig, Artificial Intelligence: A Modern Approach, Pearson, 2022. Theo danh mục tài liệu học phần.',
    '[2] Lê Văn Phùng, Quách Xuân Trưởng, Khai phá dữ liệu, NXB Thông tin và Truyền thông, 2017. Theo danh mục học phần.',
    '[3] F. M. Harper and J. A. Konstan, “The MovieLens Datasets: History and Context,” ACM TiiS, vol. 5, no. 4, article 19, 2015. doi:10.1145/2827872.',
    '[4] R. Agrawal and R. Srikant, “Fast Algorithms for Mining Association Rules,” Proc. 20th VLDB, 1994, pp. 487–499. https://www.vldb.org/conf/1994/P487.PDF.',
    '[5] scikit-learn developers, scikit-learn 1.6.1 documentation: https://scikit-learn.org/1.6/; Bernoulli NB: https://scikit-learn.org/1.6/modules/naive_bayes.html#bernoulli-naive-bayes. Truy cập 08/12/2026.',
    '[6] mlxtend documentation: https://rasbt.github.io/mlxtend/user_guide/frequent_patterns/apriori/ — frequent itemsets reference.',
    '[7] Streamlit documentation: https://docs.streamlit.io/ — dashboard and AppTest.',
    '[8] GroupLens, MovieLens 1M: https://grouplens.org/datasets/movielens/1m/ — dữ liệu, schema và điều kiện sử dụng.',
    '[9] TensorFlow Datasets, movielens checksum registry: https://github.com/tensorflow/datasets/blob/master/tensorflow_datasets/url_checksums/movielens.txt.',
    '[10] Khoa Công nghệ thông tin, Trường Đại học Điện lực, Hướng dẫn thi báo cáo chuyên đề và danh mục đề tài, học phần 004759, học kỳ I, năm học 2026–2027. Tài liệu yêu cầu do người dùng cung cấp.',
    'Mã nguồn tham khảo thuật toán: nguyên lý trong [4], đối chiếu API [5]–[6]. Các module viết từ đầu trong dự án có hỗ trợ AI; xem phụ lục khai báo.'
], kind='references')
add(10, 'PHỤ LỤC A. Chạy lại và cấu hình thực nghiệm', [
    'Tạo môi trường Python 3.12, cài requirements.txt. Trong dự án hiện tại, dùng trực tiếp .venv/Scripts/python.exe. Tải dữ liệu bằng scripts/download_data.py; script kiểm tra SHA-256 trước giải nén và giữ nguyên dữ liệu gốc.',
    'Chạy scripts/run_pipeline.py để lần lượt chuẩn bị, phân lớp, luật, phân cụm/đồ thị và đánh giá cuối. Có thể chạy --stage prepare/classify/rules/cluster/evaluate. Tạo báo cáo bằng scripts/build_publication.py, node scripts/render_documents.mjs --report-only, node scripts/export_report_pdf.mjs rồi scripts/finalize_docx.py và scripts/inspect_publication.py; thư viện Node.js cài bằng npm ci --ignore-scripts.',
    'Mở dashboard bằng python -m streamlit run app/dashboard.py. scripts/capture_demo.mjs chụp ảnh thực bằng Edge; hướng dẫn chi tiết và phiên bản thư viện nằm trong README, requirements.txt và package-lock.json.',
    'Đổi support để minh họa bằng --stage rules --support 0.1; đổi số cụm bằng --stage cluster --clusters 3. Các kết quả demo được ghi riêng, không thay thế artifacts chốt phục vụ đánh giá và báo cáo.',
    f"Dấu vân tay cấu hình đánh giá: {evaluation['selection_fingerprint']}. Test đã được đọc để đánh giá; nếu thay đổi cấu hình sau đó, phải lưu thí nghiệm mới và công khai việc đã xem test."
], kind='appendix')
apriori_excerpt = (ROOT / 'src/association/apriori.py').read_text(encoding='utf-8').splitlines()[32:50]
nb_excerpt = (ROOT / 'src/classification/naive_bayes.py').read_text(encoding='utf-8').splitlines()[24:35]
add(10, 'PHỤ LỤC B. Trích đoạn thuật toán viết từ đầu', [
    'Hai trích đoạn minh họa phần giao/tỉa tập mục và tính xác suất Bernoulli NB; mã đầy đủ, kiểm tra và đối chiếu nằm trong source. Mỗi trích đoạn dưới 30 dòng. Việc có mã viết từ đầu không thay thế quy định nhóm phải tự thực hiện phần bắt buộc.',
    'Apriori: giao bitset để đếm đồng xuất hiện; Bernoulli NB: tổng log-xác suất có mặt/vắng mặt và chuẩn hóa logsumexp. Nhóm cần tự giải thích dữ liệu đầu vào, smoothing, trường hợp biên và kết quả so thư viện.'
], code=['\n'.join(apriori_excerpt), '\n'.join(nb_excerpt)], kind='appendix')
members = info.get('members') or [{'name': '', 'student_id': '', 'role': role} for role in ['D3', 'D4a', 'D4b', 'D4c']]
add(10, 'PHỤ LỤC C. Phân công và khai báo hỗ trợ AI', [
    'Công cụ: Codex/OpenAI. Phạm vi: thiết kế và mã pipeline, các thuật toán tham khảo viết từ đầu, kiểm tra, dashboard, biểu đồ, bản nháp văn bản, DOCX/PDF và slide. Không tuyên bố đây là mã hoặc diễn giải do sinh viên tự viết.',
    'Mục 3.5 của hướng dẫn học phần không cho dùng AI sinh toàn bộ phần phải tự lập trình hoặc phần diễn giải kết quả. Vì bản tham khảo hiện có hỗ trợ AI ở những phần đó, nhóm cần tự thực hiện/kiểm chứng và xác nhận với giảng viên cách sử dụng trước khi nộp. Không xóa khai báo hoặc gán công lao giả.',
    'Bảng dưới là chỗ điền thông tin thực tế; tỷ lệ đóng góp và chữ ký chưa có. Mỗi thành viên phải lập trình một phần D3/D4a/D4b/D4c, giải thích phần của mình và hiểu các phát hiện chính. Ngày thi và hạn nộp cụ thể chưa được cung cấp.'
], table=pd.DataFrame([[member.get('name') or 'Chưa cung cấp', member.get('student_id') or 'Chưa cung cấp', member.get('role') or '', 'Chưa xác nhận'] for member in members], columns=['Họ tên', 'MSSV', 'Phần phụ trách', 'Đóng góp/chữ ký']), kind='appendix')

body_count = sum(page['kind'] == 'body' for page in pages)
report_spec = {'title': 'PT10 — Phân tích hành vi xem phim và gợi ý dựa trên luật kết hợp', 'date': '2026-12-08',
               'status': 'AI-assisted report draft with verified experiment results; member details pending', 'body_sections': body_count,
               'project_info': info, 'evaluation_fingerprint': evaluation['selection_fingerprint'], 'pages': pages}
write_json(REPORTS / 'project_report.spec.json', report_spec)
html_pages = []
md = ['# ' + report_spec['title'], '', '**Bản tham khảo kỹ thuật có hỗ trợ AI; cần nhóm kiểm chứng trước khi nộp.**', '']
for page in pages:
    md.extend(['## ' + page['title'], '', *[text + '\n' for text in page['paragraphs']]])
    chunks = ['<h1>' + html.escape(page['title']) + '</h1>']
    chunks.extend('<p>' + html.escape(text) + '</p>' for text in page['paragraphs'])
    if 'table' in page:
        block = page['table']
        frame = pd.DataFrame(block['rows'], columns=block['columns'])
        chunks.extend(['<p class="caption">' + html.escape(block['caption']) + '</p>', frame.to_html(index=False, escape=True, border=0)])
        md.extend([block['caption'], '', frame.to_csv(index=False), ''])
    for image in page['images']:
        relative = ('../' + image['file']) if image['file'].startswith('demo/') else image['file'].replace('reports/', '', 1)
        chunks.extend([f'<img src="{html.escape(relative)}" alt="{html.escape(image["caption"])}">', '<p class="caption">' + html.escape(image['caption']) + '</p>'])
        md.extend([f'![{image["caption"]}]({relative})', ''])
    for code in page.get('code', []):
        chunks.append('<pre>' + html.escape(code) + '</pre>')
        md.extend(['```python', code, '```', ''])
    html_pages.append('<section>' + '\n'.join(chunks) + '</section>')
style = 'body{font:13pt/1.3 "Times New Roman",serif;margin:0;background:#edf1f7}section{background:white;max-width:160mm;margin:20px auto;padding:20mm 20mm 20mm 30mm;break-after:page}h1{font-size:16pt}img{max-width:100%;max-height:135mm;object-fit:contain}table{border-collapse:collapse;width:100%;font-size:11pt}td,th{border:1px solid #cbd5e1;padding:5px}th{background:#eef3ff}.caption{font-size:11pt}pre{white-space:pre-wrap;font-size:9pt}@media print{@page{size:A4;margin:20mm 20mm 20mm 30mm}body{background:white}section{margin:0;padding:0;max-width:none}}'
(REPORTS / 'report_preview.html').write_text('<!doctype html><html lang="vi"><meta charset="utf-8"><title>PT10 report</title><style>' + style + '</style><body>' + '\n'.join(html_pages) + '</body></html>', encoding='utf-8')
(REPORTS / 'report.md').write_text('\n'.join(md).rstrip() + '\n', encoding='utf-8')

slides = [
    {'title': 'CineScope · Hiểu khán giả, gợi ý có lý do', 'bullets': ['PT10 · Học phần 004759', 'MovieLens 1M · CRISP-DM', 'Bản kỹ thuật có hỗ trợ AI — nhóm kiểm chứng trước khi nộp']},
    {'title': 'Bốn câu hỏi dẫn dắt phân tích', 'bullets': ['Phim nào thường được thích cùng nhau?', 'Có những nhóm khán giả nào?', 'Dự đoán đánh giá tích cực được không?', 'Phim nào giữ vai trò trung tâm trong mạng?']},
    {'title': 'Dữ liệu và chất lượng đầu vào', 'bullets': [f"{eda['ratings']:,} đánh giá · {eda['users']:,} người dùng · {eda['catalog_movies']:,} phim", 'Không có ô thiếu/cặp đánh giá trùng; 177 phim chưa được đánh giá', 'Giữ 15 mã vùng cảnh báo; chưa đánh giá vẫn là chưa biết'], 'image': 'reports/figures/01_rating_distribution.png'},
    {'title': 'Chia thời gian trước tiền xử lý có học', 'bullets': ['Train 700.148 · Validation 150.029 · Test 150.032', 'Không tách nhóm timestamp; lịch sử train loại hàng hiện tại', 'Validation/test dùng thống kê train đóng băng; chọn tham số bằng 3-fold thời gian']},
    {'title': 'Ma trận thưa và SVD', 'bullets': [f"64 thành phần giữ {preparation['svd_explained_variance'] * 100:.1f}% phương sai", 'Ô 0 là chưa có tương tác tích cực, không phải nhãn không thích', 'SVD fit trên train; không tuyên bố đã cải thiện phân lớp'], 'image': 'reports/figures/08_svd_variance.png'},
    {'title': 'Apriori và khảo sát ngưỡng', 'bullets': [f"{rule_selection['rules']:,} luật · support {rule_selection['support']} · confidence {rule_selection['confidence']}", 'Top 120 phim thích trong train; tối đa 3 mục', 'Tập mục và số đếm khớp mlxtend trên cùng dữ liệu'], 'image': 'reports/figures/09_rule_threshold_survey.png'},
    {'title': 'Giải thích một gợi ý bằng luật', 'bullets': [f"{five.iloc[0].antecedent_titles} → {five.iloc[0].consequent_titles}", f"Confidence {five.iloc[0].confidence:.3f} · Lift {five.iloc[0].lift:.3f}", 'Đọc thêm Kulczynski và IR; quan hệ đồng sở thích không phải nhân quả']},
    {'title': 'Phân lớp: so với mô hình cơ sở', 'bullets': [f"Logistic test AUC {chosen['roc_auc']:.4f} · F1 {chosen['f1']:.4f}", f"Ngưỡng {chosen['threshold']} chọn trên validation", 'NB viết từ đầu khớp thư viện; công khai hỗ trợ AI'], 'image': 'reports/figures/16_roc_pr.png'},
    {'title': 'Nhóm khán giả: chân dung có giới hạn', 'bullets': [f"K-means k={cluster_selection['k']} · silhouette {cluster_selection['silhouette']:.3f}", 'Action / Drama và Drama / Comedy là nhãn mô tả từ kết quả', 'Người thiếu 5 phim thích không bị gán cụm giả'], 'image': 'reports/figures/12_cluster_portraits.png'},
    {'title': 'Đồ thị phim từ luật đơn', 'bullets': [f"{len(graph['nodes'])} nút · {len(graph['edges'])} cạnh có hướng", 'Trọng số lift; PageRank tính trên mạng đầy đủ', 'Phim trung tâm không đồng nghĩa phim tốt nhất'], 'image': 'reports/figures/14_movie_network.png'},
    {'title': 'Gợi ý theo thời gian: chưa vượt baseline', 'bullets': [f"Recall@10 luật {rec['recall_at_k']:.5f} · Phổ biến {popular['recall_at_k']:.5f}", f"{rec['eligible_users']:,} người đủ điều kiện · {rec['cold_users']} cold-start", 'Giữ nguyên test; không chỉnh ngưỡng để làm đẹp kết quả'], 'image': 'reports/figures/17_recommendation_comparison.png'},
    {'title': 'Demo: lọc → gợi ý → giải thích', 'bullets': ['Một màn hình, 5 KPI, bộ lọc tuổi/cụm/thể loại', 'Chọn người dùng hoặc phim thích; loại phim đã đánh giá', 'Khi không có luật: fallback phổ biến, ghi rõ lý do'], 'image': 'demo/01_dashboard_overview.png'},
    {'title': 'Khuyến nghị và việc nhóm cần hoàn thiện', 'bullets': ['Dùng luật để giải thích; duy trì baseline và fallback', 'Cải tiến trên một đợt dữ liệu đánh giá mới', 'Điền thành viên, đóng góp; tự kiểm chứng phần tự lập trình và diễn giải theo mục 3.5', 'Mã, cấu hình, bảng, hình và checksum có thể chạy lại']},
]
write_json(REPORTS / 'slides.spec.json', {'title': report_spec['title'], 'slides': slides})
write_json(REPORTS / 'publication_manifest.json', {'body_sections': body_count, 'planned_pages': len(pages), 'slides': len(slides), 'figures_in_body': sum(len(page['images']) for page in pages if page['kind'] == 'body'), 'status': report_spec['status']})
print(f'Publication JSON ready: {body_count} content sections, {len(pages)} planned pages, {len(slides)} slides.')
