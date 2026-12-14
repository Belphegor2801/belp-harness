# Phân Hệ Slowtest (Slow-Loop Subsystem) — Belp Harness

> **Kiến trúc Vòng Lặp Chậm (System 2 Slow-Loop Continual Evolution Engine)**  
> Chuyên trách khảo thí toàn diện 5,251 bài toán thực tế quy mô lớn, tính toán năng lực bước nhảy (Scaffolding Gain), kiểm soát tài nguyên token, ghi nhận nhật ký mô phỏng tường thuật và tự động học bù quy tắc mới.

---

## 1. Cấu Trúc Thư Mục Phân Hệ (`agy/slowtest/`)

```
agy/slowtest/
├── orchestrator.py            # Bộ điều phối Vòng Lặp Chậm (Slow-Loop Continual Evolution Engine)
├── comparator.py              # Động cơ so sánh đối chiếu trước/sau trên toàn bộ 5 bộ benchmark full
├── swe_runner.py              # Động cơ khảo thí SWE-bench Full (2,294 tasks) & Docker container pytest
├── simulation_logger.py       # Động cơ ghi nhật ký mô phỏng toàn diện quá trình chạy
├── logs/                      # Thư mục lưu trữ nhật ký mô phỏng
│   ├── latest_simulation.md   # Bản nhật ký mô phỏng chi tiết phiên chạy gần nhất (Markdown trực quan)
│   ├── SL-SIM-*.md            # Bản lưu trữ nhật ký mô phỏng theo từng phiên chạy
│   └── simulation_history.jsonl # Sổ cái máy đọc lưu vết tuần tự (append-only trace)
├── __init__.py                # Package exports
└── README.md                  # Tài liệu kiến trúc và hướng dẫn vận hành
```

---

## 2. Các Bộ Benchmark Khảo Thí (5,251 Tasks)

1. **Extended Open-World 500 Corpus** (`extended_500_corpus.json`): 500 bài thuộc 4 miền cốt lõi (WorkBuddy, JobBench, LAB Legal, Adversarial).
2. **OpenAI HumanEval** (`human_eval_full.json`): 164 bài toán lập trình thuật toán Python.
3. **Google Research MBPP** (`mbpp_full.json`): 974 bài tập lập trình cơ bản và xử lý cấu trúc dữ liệu.
4. **OpenAI GSM8K** (`gsm8k_full.json`): 1,319 bài toán suy luận số học đa bước.
5. **SWE-bench Full** (`swe_bench_full.json`): 2,294 bài toán sửa lỗi mã nguồn thực tế trên 12 kho phần mềm Python đầu ngành (Django, SymPy, Scikit-learn, Sphinx, Matplotlib, Pytest, Xarray, Astropy, Pylint, Requests, Seaborn, Flask).

---

## 3. Lệnh Vận Hành & Khảo Thí

### 3.1. Chạy Chu Trình Vòng Lặp Chậm Toàn Diện (Mặc định 5,251 Tasks)
```bash
python agy/slowtest/orchestrator.py --run-once --notify-telegram
```
Hoặc qua lối tắt tại thư mục gốc:
```bash
python slowtest/run.py --run-once --notify-telegram
```

### 3.2. Chạy Đối Chiếu So Sánh Năng Lực Bước Nhảy (Before vs After)
```bash
python agy/slowtest/comparator.py --notify-telegram
```

### 3.3. Chạy Khảo Thí SWE-bench Full & Docker Pytest
```bash
python agy/slowtest/swe_runner.py --audit-full --test-docker pallets__flask-4045
```

### 3.4. Kiểm Tra Tự Động (Self-Test)
```bash
python agy/slowtest/orchestrator.py --self-test
python agy/slowtest/comparator.py --self-test
```

---

## 4. Nhật Ký Mô Phỏng (Simulation Journal)

Mỗi lần chạy slowtest, hệ thống tự động sinh ra:
1. **`agy/slowtest/logs/latest_simulation.md`**: Bản tường thuật đầy đủ quá trình chạy, từ bước tiền kiểm tra, nạp dữ liệu, diễn giải mô phỏng từng bộ test, so sánh Before vs After, đo lường token, tới kiểm định Zero-Regression và phát sóng Telegram.
2. **`agy/slowtest/logs/simulation_history.jsonl`**: Bản lưu vết máy đọc tuần tự cho các công cụ giám sát và telemetry.
3. Đồng bộ với sổ cái **`agy/history/slow_loop_runs.jsonl`**.

---

## 5. Bộ Dữ Liệu Harness² (Tải ngoài & Giấy phép)

Các tập dữ liệu đầy đủ và workspace đính kèm của Harness² không được commit vào repo (lưu tại `temp/harness2_datasets/`, đã được `.gitignore`):

1. **WorkBuddy-Bench (`260` tasks):** `tencent/workbuddy-bench` trên HuggingFace (`wb-bench-{office,web,code,sec}-v1.0.tar.gz`) — tuân theo giấy phép của Tencent WorkBuddy-Bench.
2. **JobBench (`128` tasks):** `JobBench/job-bench` trên HuggingFace (`dataset/` và `dataset_easy/`) — tuân theo giấy phép của JobBench.
3. **Harvey LAB (`1,143` tasks):** Chỉ sử dụng khi có quyền truy cập và tuân thủ điều khoản cấp phép gốc của Harvey / Legal Agent Benchmark (không phân phối lại dữ liệu thô trong repo).

Khi chạy đối chiếu `live_benchmark_runner.py --harness2 --rubric-judge`, bắt buộc truyền `--judge-model` **khác** `--model` để bảo đảm nguyên tắc không tự chấm bài.
