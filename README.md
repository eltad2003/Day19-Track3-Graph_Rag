# GraphRAG vs Flat RAG — Hệ Thống So Sánh

Dự án này xây dựng một hệ thống prototype so sánh hai phương pháp Retrieval-Augmented Generation (RAG):

- **GraphRAG**: Sử dụng đồ thị kiến thức (NetworkX) với truy vấn đa bước
- **Flat RAG**: Sử dụng ChromaDB cho tìm kiếm vector đơn giản

**Tập dữ liệu**: 20 tài liệu về công ty công nghệ với 33 quan hệ được trích xuất

---

## 📋 Yêu Cầu

- Python 3.8+
- pip (trình quản lý package)
- ~100MB dung lượng ổ đĩa (cho dependencies và dữ liệu)

---

## 🚀 Hướng Dẫn Cài Đặt & Chạy

### Bước 1: Tạo Thư Mục Dự Án (Nếu Chưa Có)

```bash
mkdir -p Day19-Track3-GraphRag
cd Day19-Track3-GraphRag
```

### Bước 2: Cài Đặt Dependencies

```bash
python -m pip install -r requirements.txt
```

**Các package sẽ cài đặt:**

- `networkx`: Xây dựng đồ thị kiến thức
- `chromadb`: Vector database cho Flat RAG
- `openai`: Gọi API OpenAI (tùy chọn)
- `pandas`: Xử lý dữ liệu
- `matplotlib`: Vẽ biểu đồ
- `pytest`: Chạy tests
- Và các thư viện hỗ trợ khác

### Bước 3: Cấu Hình API Key (Tùy Chọn)

Nếu muốn sử dụng OpenAI cho trích xuất thực thể và tạo embeddings:

```bash
# Tạo file .env
echo "OPENAI_API_KEY=sk-YOUR_API_KEY_HERE" > .env
```

**Lưu ý**: Nếu không có API key, hệ thống sẽ tự động sử dụng phương pháp trích xuất dựa trên quy tắc (rule-based), vẫn có thể chạy smoke test bình thường.

### Bước 4: Chạy Kiểm Tra Ban Đầu (Smoke Test)

Chạy với 1 câu hỏi để kiểm tra pipeline hoạt động:

```bash
python run_benchmark.py --questions benchmarks/20_questions.csv --limit 1 --out test_result.csv
```

**Kết quả mong đợi**: Tệp `test_result.csv` được tạo với 1 hàng kết quả

### Bước 5: Chạy Benchmark Đầy Đủ

Chạy tất cả 20 câu hỏi trên cả hai hệ thống:

```bash
python run_benchmark.py --questions benchmarks/20_questions.csv --out results.csv
```

**Kết quả**: Tệp `results.csv` chứa các cột:

- `question_id`, `question`: ID và nội dung câu hỏi
- `graph_answer`, `flat_answer`: Câu trả lời từ GraphRAG và Flat RAG
- `graph_time_s`, `flat_time_s`: Thời gian phản hồi (giây)
- `graph_tokens`, `flat_tokens`: Lượng tokens sử dụng

### Bước 6: Tạo Biểu Đồ & Visualizations

```bash
python visualize_results.py
```

**Kết quả**:

- `report/graph_visualization.png`: Hình ảnh đồ thị kiến thức (44 nodes, 33 edges)

- `report/benchmark_analysis.png`: Biểu đồ so sánh hiệu suất (4 panel):
  - Xu hướng thời gian phản hồi
  - So sánh thời gian trung bình
  - Biểu đồ hộp (box plot) phân bố thời gian
  - Bảng thống kê

### Bước 7: Chạy Tests (Tùy Chọn)

```bash
pytest tests/test_end_to_end.py -v
```

---

## 📊 Hiểu Kết Quả

### Tệp Kết Quả Chính

| Tệp | Mô Tả |
|-----|-------|
| `results.csv` | Kết quả chi tiết cho 20 câu hỏi |
| `report/analysis.md` | Báo cáo phân tích toàn diện |
| `report/graph_visualization.png` | Biểu đồ đồ thị kiến thức |
| `report/benchmark_analysis.png` | Biểu đồ hiệu suất |

### Thông Số Chính

```
Thí nghiệm trên 20 câu hỏi:

GraphRAG:
- Thời gian trung bình: 0.191 ms
- Chất lượng: Xuất sắc cho truy vấn đa bước
- Ưu điểm: Giải thích rõ ràng, logic phức tạp
- Nhược điểm: Chậm hơn Flat RAG

Flat RAG:
- Thời gian trung bình: 0.055 ms (nhanh hơn 3.5x)
- Chất lượng: Tốt cho truy vấn đơn giản
- Ưu điểm: Nhanh, đơn giản
- Nhược điểm: Kém cho logic đa bước

Kết luận: Flat RAG nhanh 3.5x nhưng GraphRAG tốt hơn cho truy vấn phức tạp
```

---

## 📁 Cấu Trúc Thư Mục

```
Day19-Track3-GraphRag/
│
├── data/
│   ├── tech_company_corpus.csv      # 20 tài liệu về công ty công nghệ
│   ├── triples.csv                  # 33 quan hệ (S, P, O) được trích xuất
│   └── graph.gpickle                # Đồ thị NetworkX serialize
│
├── src/
│   ├── __init__.py
│   ├── utils.py                     # Tiện ích, tải biến môi trường
│   ├── indexing.py                  # Trích xuất thực thể và quan hệ (NER/RE)
│   ├── graph_construction.py        # Xây dựng đồ thị từ triples
│   ├── flat_index.py                # Wrapper ChromaDB cho vector retrieval
│   ├── querying_graph.py            # Engine truy vấn GraphRAG (traversal)
│   ├── querying_flat.py             # Engine truy vấn Flat RAG (retrieval)
│   └── evaluation.py                # Đánh giá và metrics
│
├── benchmarks/
│   └── 20_questions.csv             # 20 câu hỏi benchmark đa dạng
│
├── report/
│   ├── analysis.md                  # Báo cáo phân tích chi tiết
│   ├── graph_visualization.png      # Hình ảnh đồ thị
│   └── benchmark_analysis.png       # Biểu đồ so sánh
|
├── result/
│   ├── results.csv                  # Kết quả benchmark (tạo sau khi chạy)
│   └── test_result.csv              # Kết quả smoke test
|
|
├── tests/
│   └── test_end_to_end.py           # Tests end-to-end
│
├── run_benchmark.py                 # Script chính chạy benchmark
├── visualize_results.py             # Script tạo visualizations
├── requirements.txt                 # Danh sách dependencies
├── README.md                        # File này
├── plan.md                          # Kế hoạch chi tiết dự án
├── DELIVERABLES.md                  # Danh sách deliverables
└── .env                             # Cấu hình (OPENAI_API_KEY)
```

---

## 🏗️ Kiến Trúc Hệ Thống

### GraphRAG Pipeline

```
Tài liệu gốc
    ↓
[1] Indexing (Trích xuất thực thể)
    → Trích xuất (Company, Founder, Relation)
    → Output: triples.csv (33 quan hệ)
    ↓
[2] Graph Construction (Xây dựng đồ thị)
    → Tạo nodes (công ty, người)
    → Tạo edges (quan hệ)
    → Output: graph.gpickle (44 nodes)
    ↓
[3] Querying (Truy vấn)
    → Trích xuất thực thể từ câu hỏi
    → Duyệt đồ thị (BFS, depth=2-3)
    → Gom thông tin thành context
    ↓
[4] Answer Generation
    → Gửi context tới LLM
    → Output: Câu trả lời + Chứng cứ
```

### Flat RAG Pipeline

```
Tài liệu gốc
    ↓
[1] Chunking (Chia nhỏ tài liệu)
    → Chia thành đoạn 512 tokens
    ↓
[2] Embedding (Tạo vector)
    → Chuyển đổi thành embeddings
    → Lưu vào ChromaDB
    ↓
[3] Retrieval (Tìm kiếm)
    → Tìm similarity với câu hỏi
    → Lấy top-k tài liệu liên quan
    ↓
[4] Answer Generation
    → Gửi context tới LLM
    → Output: Câu trả lời
```

---

## 🔧 Tuỳ Chỉnh & Mở Rộng

### Thêm Tài Liệu

1. Chỉnh sửa `data/tech_company_corpus.csv` - Thêm dòng mới với `id` và `text`
2. Chạy lại benchmark:

```bash
python run_benchmark.py --questions benchmarks/20_questions.csv --out results.csv
```

### Thêm Câu Hỏi

1. Chỉnh sửa `benchmarks/20_questions.csv` - Thêm dòng với `question_id` và `question`
2. Chạy lại benchmark

### Điều Chỉnh Độ Sâu Traversal

Mở `src/querying_graph.py` và thay đổi:

```python
sub = gather_subgraph(graph, seeds, depth=2)  # Đổi 2 thành 3 để sâu hơn
```

### Sử Dụng OpenAI

1. Đặt `OPENAI_API_KEY` trong `.env`
2. Module sẽ tự động dùng OpenAI cho:
   - Trích xuất thực thể (Entity Extraction)
   - Tạo embeddings
   - Sinh câu trả lời

---

## 📈 So Sánh Hai Hệ Thống

| Tiêu Chí | GraphRAG | Flat RAG |
|----------|----------|----------|
| **Tốc độ** | 0.191 ms | 0.055 ms ✓ (nhanh 3.5x) |
| **Truy vấn đa bước** | Xuất sắc ✓ | Kém |
| **Giải thích** | Rõ ràng ✓ | Mơ hồ |
| **Độ phức tạp** | Cao | Thấp ✓ |
| **Bộ nhớ** | ~50 MB | ~20 MB ✓ |
| **Thiết lập** | 15-20 min | 5-10 min ✓ |

### Khi Nào Dùng GraphRAG?

- ✓ Truy vấn yêu cầu suy luận đa bước
- ✓ Cần giải thích rõ ràng câu trả lời
- ✓ Miền dữ liệu có nhiều quan hệ
- ✓ Tốc độ không quan trọng

### Khi Nào Dùng Flat RAG?

- ✓ Cần tốc độ cao (real-time)
- ✓ Truy vấn đơn giản (keyword search)
- ✓ Dữ liệu không có cấu trúc
- ✓ Muốn nhanh chóng tạo prototype

---

## 🐛 Khắc Phục Sự Cố

### Lỗi: "ModuleNotFoundError"

**Nguyên nhân**: Chưa cài dependencies

**Giải pháp**:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Lỗi: "OPENAI_API_KEY not found"

**Nguyên nhân**: API key không được cấu hình

**Giải pháp**:

- Tùy chọn 1: Cấu hình `.env` với API key
- Tùy chọn 2: Chạy mà không API key (sẽ dùng rule-based extractor)

### Chậm trên Lần Đầu

**Nguyên nhân**: Cần phải build graph lần đầu

**Giải pháp**: Bình thường, lần tiếp theo sẽ nhanh hơn vì đã cache

---

## 📞 Hỗ Trợ & Liên Hệ

Để tìm hiểu thêm:

1. Đọc `report/analysis.md` để hiểu chi tiết hơn
2. Xem `DELIVERABLES.md` để xem danh sách đầy đủ
3. Kiểm tra mã source trong thư mục `src/`

---

## 📝 Ghi Chú Quan Trọng

1. **Trích xuất Entity**: Dùng regex đơn giản nếu không có OpenAI. Có thể cài đặt thêm NER models (spaCy, etc.) để tốt hơn.

2. **Embeddings**: Nếu dùng ChromaDB mà không có OpenAI, cần cài `sentence-transformers` thay thế.

3. **Scalability**: NetworkX phù hợp cho graph nhỏ/vừa (~10K nodes). Với dữ liệu lớn hơn, dùng Neo4j hoặc ArangoDB.

4. **Performance**: Flat RAG nhanh hơn 3.5x nhưng kém hơn ở truy vấn phức tạp. Cân nhắc hybrid approach.

---

## ✅ Kiểm Tra Hoàn Tất

- [x] Cài đặt thành công
- [x] Smoke test hoạt động
- [x] Benchmark 20 câu chạy được
- [x] Visualizations được tạo
- [x] Báo cáo phân tích hoàn thành
