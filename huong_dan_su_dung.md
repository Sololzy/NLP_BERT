# 🎓 HƯỚNG DẪN SỬ DỤNG & KỊCH BẢN KIỂM THỬ HỆ THỐNG
## Hệ thống Trợ giảng và Quản lý Học vụ Thông minh (Smart Academic Assistant System)

Tài liệu này cung cấp hướng dẫn chi tiết cách vận hành, sử dụng các tính năng và kịch bản chạy thử nghiệm (test cases) của dự án để phục vụ việc báo cáo hoặc đánh giá.

---

## I. GIỚI THIỆU TỔNG QUAN

Hệ thống **Smart Academic Assistant** là một ứng dụng web kết hợp xử lý ngôn ngữ tự nhiên (NLP) dựa trên các mô hình học máy tiên tiến thuộc họ **Transformer (BERT)**. Hệ thống phân quyền rõ ràng thành hai vai trò: **Học viên (Student)** và **Giảng viên (Teacher)** để cung cấp các dịch vụ học thuật và quản lý tự động.

### Công nghệ lõi NLP sử dụng:
1.  **Hỏi đáp thông minh (BERT QA):** Sử dụng mô hình `deepset/bert-base-cased-squad2` hoặc `nguyenvulebinh/vi-mrc-base` để trả lời câu hỏi trực tiếp từ tài liệu ngữ cảnh được cung cấp.
2.  **Tìm kiếm ngữ cảnh tự động (SBERT Semantic Search):** Sử dụng mô hình `all-MiniLM-L6-v2` để tính toán độ tương đồng câu, tự động tìm và trích xuất tài liệu phù hợp nhất làm ngữ cảnh đưa vào mô hình BERT QA.
3.  **Tóm tắt văn bản (DistilBART):** Sử dụng mô hình `sshleifer/distilbart-cnn-12-6` để tóm tắt các đoạn văn bản dài một cách cô đọng.
4.  **Nhận diện thực thể (BERT NER):** Sử dụng mô hình `dslim/bert-base-NER` để tự động nhận dạng các thực thể tên người (PER), tổ chức (ORG), vị trí địa lý (LOC).
5.  **Quét đạo văn ngữ nghĩa (Semantic Plagiarism Check):** Sử dụng Sentence-BERT để so sánh ngữ nghĩa giữa các câu (kể cả khi đã được viết lại/paraphrased) thay vì chỉ so khớp từ khóa thông thường.

---

## II. HƯỚNG DẪN CÀI ĐẶT & KHỞI CHẠY

### 1. Yêu cầu hệ thống
*   Python từ phiên bản 3.9 trở lên.
*   Bộ nhớ RAM tối thiểu: 4GB (Khuyến nghị 8GB khi tải các mô hình học máy).
*   Kết nối Internet trong lần đầu tiên chạy để tải tự động các mô hình từ Hugging Face (~500MB).

### 2. Các bước khởi chạy
**Bước 1:** Mở terminal/CMD tại thư mục chính của dự án.
**Bước 2:** Di chuyển vào thư mục `backend` và cài đặt các thư viện cần thiết:
```bash
cd backend
pip install -r requirements.txt
```
**Bước 3:** Khởi động máy chủ phát triển (FastAPI + Uvicorn):
```bash
python run.py
```
*Màn hình hiển thị `Application startup complete` và `Serving frontend from...` tức là hệ thống đã sẵn sàng.*

**Bước 4:** Mở trình duyệt web và truy cập địa chỉ:
👉 **`http://localhost:8000`**

---

## III. HƯỚNG DẪN SỬ DỤNG VÀ KỊCH BẢN KIỂM THỬ (TEST CASES)

Để kiểm tra hệ thống, bạn có thể thực hiện theo kịch bản tuần tự dưới đây:

### Kịch bản 1: Đăng ký & Đăng nhập (Authentication)
*   **Mục tiêu:** Tạo tài khoản mới và truy cập vào đúng phân quyền.
*   **Các bước thực hiện:**
    1.  Tại trang chủ `http://localhost:8000`, góc trên bên phải có nút **`EN | VI`**. Hãy click chọn **`VI`** để chuyển toàn bộ giao diện sang Tiếng Việt.
    2.  Chọn tab **Đăng Ký** trên thẻ đăng nhập.
    3.  Nhập thông tin đăng ký cho **Học viên**:
        *   Họ và Tên: `Nguyễn Học Viên`
        *   Tên đăng nhập: `hocvien1`
        *   Email: `hocvien1@university.edu`
        *   Mật khẩu: `123456`
        *   Xác nhận mật khẩu: `123456`
        *   Chọn vai trò: **Học viên** (biểu tượng chiếc cặp 🎒).
    4.  Nhấp nút **Đăng Ký Tài Khoản**. Hệ thống sẽ tự động đăng nhập và đưa bạn vào **Cổng Học Viên** (`student.html`).
    5.  Thực hiện tương tự để đăng ký một tài khoản **Giảng viên**: Tên đăng nhập `giangvien1`, vai trò **Giảng viên** (biểu tượng 👨‍🏫).

---

### Kịch bản 2: Trợ lý Hỏi đáp AI & Xuất đoạn chat (Cổng Học Viên)
*   **Mục tiêu:** Hỏi đáp tự động dựa trên tài liệu quy chế và xuất file lưu trữ.
*   **Các bước thực hiện:**
    1.  Tại giao diện **Cổng Học Viên**, chọn chức năng **Trợ Lý Hỏi Đáp** ở thanh điều hướng bên trái.
    2.  Tại ô **Mô hình Ngôn ngữ QA**, bạn chọn nút mô hình phù hợp (ví dụ: `Tiếng Việt` nếu muốn hỏi tiếng Việt, `English` cho tiếng Anh).
    3.  Tại phần **Tài Liệu Ngữ Cảnh**, để mặc định là **Tự động Chọn (Tìm kiếm Ngữ nghĩa SBERT)**.
    4.  Nhập câu hỏi tại ô chat: *"Quy định về học bổng khuyến khích học tập là gì?"* và nhấn Enter hoặc nút **Gửi**.
    5.  **Kết quả mong đợi:** Mô hình SBERT sẽ quét các tài liệu quy chế có sẵn trong hệ thống, tìm đoạn văn phù hợp nhất làm ngữ cảnh và đưa vào mô hình BERT để trích xuất ra câu trả lời chính xác, kèm theo thanh đánh giá độ tin cậy của câu trả lời (Confidence Score).
    6.  Sau khi hoàn thành cuộc trò chuyện, nhấn nút **Xuất Đoạn Chat** ở góc trên cùng bên phải.
    7.  **Kết quả mong đợi:** Trình duyệt tải xuống một tệp tin văn bản `.txt` chứa toàn bộ nội dung câu hỏi và câu trả lời đã trò chuyện.

---

### Kịch bản 3: Tóm tắt & Trích xuất thực thể NER (Cổng Học Viên / Giảng Viên)
*   **Mục tiêu:** Rút gọn tài liệu dài và nhận diện các tên riêng, địa danh.
*   **Các bước thực hiện (Tóm tắt):**
    1.  Chọn mục **Tóm Tắt Văn Bản** (hoặc **Tóm tắt & NER** ở tài khoản giảng viên).
    2.  Dán một đoạn văn bản tiếng Anh dài học thuật vào ô trống (Ví dụ: Một đoạn giới thiệu về Deep Learning hoặc lịch sử trường đại học).
    3.  Chọn độ dài mong muốn (Ngắn, Trung bình, Dài).
    4.  Nhấn **Tạo Bản Tóm Tắt**.
    5.  **Kết quả mong đợi:** Hệ thống hiển thị bản tóm tắt ý chính của văn bản cùng các thông số thống kê số lượng từ trước/sau tóm tắt và tỉ lệ nén dữ liệu.
*   **Các bước thực hiện (NER):**
    1.  Chuyển sang tab **Nhận Diện Thực Thể**.
    2.  Dán đoạn văn bản chứa tên người và địa điểm, ví dụ: *"Steve Jobs founded Apple in Cupertino, California."*
    3.  Nhấp nút **Trích Xuất Thực Thể**.
    4.  **Kết quả mong đợi:** Đoạn văn bản hiển thị kết quả được làm nổi bật bằng các nhãn màu sắc bắt mắt: `Steve Jobs` (nhãn **PER** - Person), `Apple` (nhãn **ORG** - Organization), `Cupertino`, `California` (nhãn **LOC** - Location).

---

### Kịch bản 4: Nộp Bài Tập & Quét Đạo Văn Tự Động (Cổng Học Viên)
*   **Mục tiêu:** Học viên nộp bài luận và hệ thống chạy quét trùng lặp ngữ nghĩa chéo ngay lập tức.
*   **Các bước thực hiện:**
    1.  Chọn mục **Nộp Bài Tập** trong cổng học viên.
    2.  Nhập tiêu đề bài tập: *"Tìm hiểu về mạng nơ-ron nhân tạo"*.
    3.  Dán nội dung bài viết của học viên vào ô nội dung.
    4.  Nhấn nút **Nộp Bài Làm**.
    5.  **Kết quả mong đợi:** Hệ thống ghi nhận bài nộp vào cơ sở dữ liệu học vụ, đồng thời tự động gọi dịch vụ SBERT quét so sánh ngữ nghĩa câu với tất cả bài nộp hiện có của các học viên khác trong hệ thống. Kết quả trả về danh sách các bài làm trùng lặp ngữ nghĩa (nếu có) kèm tỷ lệ % tương đồng.

---

### Kịch bản 5: Quản lý và Phân tích Học vụ (Bảng Giảng Viên)
*   **Mục tiêu:** Giảng viên theo dõi hệ thống, duyệt bài và quản lý tài liệu tri thức cho AI.
*   **Các bước thực hiện:**
    1.  Đăng nhập bằng tài khoản giảng viên (`giangvien1`).
    2.  Tại tab **Bảng Điều Khiển**, xem các thẻ thống kê về: Tổng số câu hỏi học viên đã hỏi, Tổng số bài tập đã nộp, Điểm đạo văn trung bình của cả lớp.
    3.  Quan sát biểu đồ **Biểu Đồ Tỉ Lệ Đạo Văn** (Plagiarism Score Distribution) vừa cập nhật:
        *   Biểu đồ cột CSS hiển thị số lượng bài nộp thuộc nhóm: **An toàn (0-25%)**, **Cảnh báo (26-50%)**, **Nguy cơ cao (>50%)** với các dải màu trực quan.
    4.  Chọn tab **Tài Liệu**: Giảng viên có thể tải lên tệp quy chế mới (định dạng `.txt` hoặc `.pdf`). Hệ thống sẽ tự động bóc tách văn bản trong file và phân mảnh làm tài liệu ngữ cảnh tham khảo mới cho học viên hỏi đáp ở Kịch bản 2.
    5.  Chọn tab **Bài Nộp Học Viên**: Giảng viên xem danh sách chi tiết tất cả bài làm của học viên, click vào từng bài nộp để xem phân tích chi tiết mức độ đạo văn chéo và chấm điểm duyệt.

---

## IV. BẢN TÓM TẮT THIẾT KẾ GIAO DIỆN (DÀNH CHO BÁO CÁO)

*   **Nguyên lý Thiết kế:** Hệ thống sử dụng phong cách **Glassmorphism** hiện đại trên nền tối (Dark Theme), kết hợp dải màu chuyển sắc (Gradients) cao cấp làm nổi bật các khu vực điều hướng quan trọng.
*   **Bố cục (Layout):**
    *   Thanh điều hướng Sidebar cố định bên trái, tích hợp bộ chuyển đổi ngôn ngữ EN/VI giúp tối ưu diện tích trải nghiệm.
    *   Khu vực chính hiển thị dạng Tab động, mang lại trải nghiệm mượt mà của một ứng dụng đơn trang (SPA) không bị giật lag khi chuyển chức năng.
    *   Hệ thống Toast thông báo thời gian thực góc màn hình thông báo trực quan trạng thái của mỗi tác vụ AI khi xử lý thành công hoặc gặp lỗi.
