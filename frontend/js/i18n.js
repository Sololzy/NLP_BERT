/**
 * i18n Localization Utility
 * Dynamically translates all DOM elements with data-i18n or data-i18n-placeholder.
 */

const TRANSLATIONS = {
  en: {
    // Brand & Sidebar
    "brand-sub-student": "Student Portal",
    "brand-sub-teacher": "Teacher Dashboard",
    "nav-qa": "QA Chatbot",
    "nav-summarize": "Summarize",
    "nav-ner": "Entity Recognition",
    "nav-submit": "Submit Work",
    "nav-history": "My Submissions",
    "nav-dashboard": "Dashboard",
    "nav-plagiarism": "Plagiarism Check",
    "nav-submissions": "Submissions",
    "nav-documents": "Documents",
    "nav-sum-ner": "Summarize & NER",
    "nav-logout": "Logout",

    // Common labels
    "welcome": "Welcome",
    "student": "Student",
    "teacher": "Teacher",

    // Login Page
    "login-title": "Smart Academic Assistant",
    "login-subtitle": "BERT-powered QA & Plagiarism Detection",
    "tab-signin": "Sign In",
    "tab-register": "Create Account",
    "label-username": "Username",
    "placeholder-username": "Enter your username",
    "label-password": "Password",
    "placeholder-password": "Enter your password",
    "label-fullname": "Full Name",
    "placeholder-fullname": "John Doe",
    "label-email": "Email",
    "placeholder-email": "john@university.edu",
    "label-confirm": "Confirm Password",
    "placeholder-confirm": "Re-enter password",
    "label-select-role": "Select Your Role",
    "btn-signin": "Sign In",
    "btn-register": "Create Account",

    // QA Tab
    "qa-title": "AI Question Answering",
    "qa-desc": "Ask anything about university regulations, scholarships, exams, and more",
    "qa-context-label": "📚 Context Document:",
    "qa-context-auto": "🔍 Auto-Select (SBERT Semantic Search)",
    "qa-model-label": "🌐 QA Language Model:",
    "placeholder-chat": "Type your question here… (Enter to send)",
    "btn-send": "Send ➤",
    "btn-export-chat": "📥 Export Chat",

    // Summarize Tab
    "sum-title": "Text Summarization",
    "sum-desc": "Generate concise summaries using DistilBART — BERT-based abstractive summarization",
    "sum-info": "Model: sshleifer/distilbart-cnn-12-6 — Abstractive summarization (generates new sentences, not just extracts). Best for English academic text.",
    "sum-label-text": "📄 Text to Summarize",
    "sum-placeholder": "Paste your academic text here (minimum 50 characters)…",
    "sum-label-len": "Max Summary Length (tokens)",
    "sum-len-short": "Short (~80 tokens)",
    "sum-len-medium": "Medium (~150 tokens)",
    "sum-len-long": "Long (~250 tokens)",
    "btn-generate-sum": "📝 Generate Summary",

    // NER Tab
    "ner-title": "Named Entity Recognition",
    "ner-desc": "Extract persons, organizations, and locations from academic text using BERT-NER",
    "ner-label-text": "📄 Input Text",
    "ner-placeholder": "Enter text to analyze for named entities…",
    "btn-extract": "🏷️ Extract Entities",

    // Submit Tab
    "submit-title": "Submit Assignment",
    "submit-desc": "Submit your work for review. Automatic plagiarism check will run against all existing submissions.",
    "submit-info": "Your submission will automatically be compared against all existing submissions using BERT semantic similarity.",
    "submit-label-title": "Assignment Title",
    "submit-placeholder-title": "e.g. Essay on Machine Learning",
    "submit-label-content": "Content",
    "submit-placeholder-content": "Paste or type your assignment content here…",
    "btn-submit": "📤 Submit Assignment",

    // Submissions History
    "history-title": "My Submissions",
    "history-desc": "Track the status of your submitted assignments",

    // Teacher Dashboard
    "dashboard-title": "Dashboard",
    "dashboard-desc": "Overview of student activity and system analytics",
    "stat-total-q": "Total Questions",
    "stat-total-sub": "Total Submissions",
    "stat-avg-plag": "Avg Plagiarism Score",
    "stat-reg-students": "Registered Students",
    "top-questions": "🔥 Top Questions",
    "recent-activity": "🕐 Recent Activity",
    "plag-dist-title": "📊 Plagiarism Score Distribution",
    "plag-dist-safe": "Safe (0-25%)",
    "plag-dist-warning": "Warning (26-50%)",
    "plag-dist-danger": "High Risk (>50%)",

    // Teacher Plagiarism Checker
    "plag-title": "Plagiarism Checker",
    "plag-desc": "BERT-powered semantic similarity detection — catches paraphrased plagiarism",
    "plag-label-src": "📗 Source / Reference Text",
    "plag-placeholder-src": "Paste the original reference text here…",
    "plag-label-tgt": "📕 Target / Text to Check",
    "plag-placeholder-tgt": "Paste the text you want to check for plagiarism…",
    "plag-label-threshold": "Similarity Threshold",
    "btn-check-plag": "🔍 Check Plagiarism",

    // Teacher Submissions Tab
    "teacher-sub-title": "Student Submissions",
    "teacher-sub-desc": "Review and check submitted assignments. Auto-plagiarism scores are computed at submission time.",

    // Teacher Documents Tab
    "doc-title": "Document Management",
    "doc-desc": "Upload and manage reference contexts used by the QA Chatbot (TXT or PDF files)",
    "doc-label-upload": "📤 Upload New Context Document",
    "doc-label-title": "Document Title",
    "doc-placeholder-title": "e.g. Student Handbook 2024",
    "doc-label-file": "Select File (PDF or TXT)",
    "btn-upload": "⚡ Upload & Parse",
    "doc-list-title": "📚 Existing Reference Documents",

    // Teacher Summarize & NER Tab
    "teacher-sum-title": "AI Text Tools",
    "teacher-sum-desc": "Quick access to DistilBART Summarization and BERT Named Entity Recognition",
  },
  vi: {
    // Brand & Sidebar
    "brand-sub-student": "Cổng Học Viên",
    "brand-sub-teacher": "Bảng Giảng Viên",
    "nav-qa": "Trợ Lý Hỏi Đáp",
    "nav-summarize": "Tóm Tắt Văn Bản",
    "nav-ner": "Nhận Diện Thực Thể",
    "nav-submit": "Nộp Bài Tập",
    "nav-history": "Lịch Sử Nộp Bài",
    "nav-dashboard": "Bảng Tổng Quan",
    "nav-plagiarism": "Kiểm Tra Đạo Văn",
    "nav-submissions": "Bài Nộp Học Viên",
    "nav-documents": "Quản Lý Tài Liệu",
    "nav-sum-ner": "Tóm Tắt & NER",
    "nav-logout": "Đăng Xuất",

    // Common labels
    "welcome": "Chào mừng",
    "student": "Học viên",
    "teacher": "Giảng viên",

    // Login Page
    "login-title": "Trợ Lý Học Vụ Thông Minh",
    "login-subtitle": "Hỏi đáp BERT & Kiểm tra đạo văn ngữ nghĩa",
    "tab-signin": "Đăng Nhập",
    "tab-register": "Đăng Ký",
    "label-username": "Tên đăng nhập",
    "placeholder-username": "Nhập tên đăng nhập của bạn",
    "label-password": "Mật khẩu",
    "placeholder-password": "Nhập mật khẩu của bạn",
    "label-fullname": "Họ và Tên",
    "placeholder-fullname": "Nguyễn Văn A",
    "label-email": "Email",
    "placeholder-email": "anv@university.edu",
    "label-confirm": "Xác nhận mật khẩu",
    "placeholder-confirm": "Nhập lại mật khẩu",
    "label-select-role": "Chọn vai trò của bạn",
    "btn-signin": "Đăng Nhập",
    "btn-register": "Đăng Ký Tài Khoản",

    // QA Tab
    "qa-title": "Hỏi Đáp Thông Minh AI",
    "qa-desc": "Hỏi bất cứ điều gì về quy chế học vụ, học bổng, kỳ thi, và các thông tin khác",
    "qa-context-label": "📚 Tài Liệu Ngữ Cảnh:",
    "qa-context-auto": "🔍 Tự động Chọn (Tìm kiếm Ngữ nghĩa SBERT)",
    "qa-model-label": "🌐 Mô hình Ngôn ngữ QA:",
    "placeholder-chat": "Nhập câu hỏi của bạn tại đây… (Ấn Enter để gửi)",
    "btn-send": "Gửi ➤",
    "btn-export-chat": "📥 Xuất Đoạn Chat",

    // Summarize Tab
    "sum-title": "Tóm Tắt Văn Bản",
    "sum-desc": "Tạo bản tóm tắt ngắn gọn bằng DistilBART — Mô hình tóm tắt sinh nghĩa",
    "sum-info": "Mô hình: sshleifer/distilbart-cnn-12-6 — Tóm tắt sinh nghĩa (tạo ra câu mới, không chỉ trích xuất). Tốt nhất cho văn bản học thuật tiếng Anh.",
    "sum-label-text": "📄 Văn Bản Cần Tóm Tắt",
    "sum-placeholder": "Dán văn bản học thuật của bạn vào đây (tối thiểu 50 ký tự)…",
    "sum-label-len": "Độ Dài Tối Đa (tokens)",
    "sum-len-short": "Ngắn (~80 tokens)",
    "sum-len-medium": "Trung bình (~150 tokens)",
    "sum-len-long": "Dài (~250 tokens)",
    "btn-generate-sum": "📝 Tạo Bản Tóm Tắt",

    // NER Tab
    "ner-title": "Nhận Diện Thực Thể (NER)",
    "ner-desc": "Trích xuất thông tin Tên người, Tổ chức, Địa điểm từ văn bản bằng BERT-NER",
    "ner-label-text": "📄 Văn Bản Đầu Vào",
    "ner-placeholder": "Nhập văn bản cần phân tích thực thể…",
    "btn-extract": "🏷️ Trích Xuất Thực Thể",

    // Submit Tab
    "submit-title": "Nộp Bài Tập",
    "submit-desc": "Nộp bài làm của bạn để đánh giá. Hệ thống sẽ tự động quét đạo văn ngữ nghĩa với các bài nộp khác.",
    "submit-info": "Bài làm của bạn sẽ được so sánh tự động với toàn bộ cơ sở dữ liệu bài nộp bằng giải thuật tương đồng ngữ nghĩa BERT.",
    "submit-label-title": "Tiêu Đề Bài Tập",
    "submit-placeholder-title": "Ví dụ: Bài luận về Trí tuệ Nhân tạo",
    "submit-label-content": "Nội Dung Bài Làm",
    "submit-placeholder-content": "Dán hoặc viết nội dung bài làm của bạn vào đây…",
    "btn-submit": "📤 Nộp Bài Làm",

    // Submissions History
    "history-title": "Lịch Sử Bài Nộp",
    "history-desc": "Theo dõi trạng thái và kết quả kiểm tra các bài tập đã nộp",

    // Teacher Dashboard
    "dashboard-title": "Bảng Điều Khiển",
    "dashboard-desc": "Tổng quan hoạt động của học viên và số liệu phân tích hệ thống",
    "stat-total-q": "Tổng số câu hỏi",
    "stat-total-sub": "Tổng số bài nộp",
    "stat-avg-plag": "Tỷ lệ đạo văn trung bình",
    "stat-reg-students": "Học viên đăng ký",
    "top-questions": "🔥 Câu Hỏi Phổ Biến",
    "recent-activity": "🕐 Hoạt Động Gần Đây",
    "plag-dist-title": "📊 Biểu Đồ Tỉ Lệ Đạo Văn",
    "plag-dist-safe": "An toàn (0-25%)",
    "plag-dist-warning": "Cảnh báo (26-50%)",
    "plag-dist-danger": "Nguy cơ cao (>50%)",

    // Teacher Plagiarism Checker
    "plag-title": "Kiểm Tra Đạo Văn Ngữ Nghĩa",
    "plag-desc": "Phát hiện đạo văn ngữ nghĩa bằng BERT — Phát hiện cả các câu đã được viết lại (paraphrased)",
    "plag-label-src": "📗 Văn Bản Nguồn / Tham Chiếu",
    "plag-placeholder-src": "Dán văn bản gốc dùng để đối chiếu vào đây…",
    "plag-label-tgt": "📕 Văn Bản Kiểm Tra / Cần Quét",
    "plag-placeholder-tgt": "Dán văn bản cần kiểm tra đạo văn vào đây…",
    "plag-label-threshold": "Ngưỡng Phát Hiện Đạo Văn",
    "btn-check-plag": "🔍 Quét Đạo Văn",

    // Teacher Submissions Tab
    "teacher-sub-title": "Quản Lý Bài Nộp Học Viên",
    "teacher-sub-desc": "Đánh giá bài nộp. Tỉ lệ đạo văn chéo được tính toán tự động ngay lúc học viên nộp bài.",

    // Teacher Documents Tab
    "doc-title": "Quản Lý Tài Liệu Ngữ Cảnh",
    "doc-desc": "Tải lên và quản lý các tài liệu tham khảo cho Chatbot QA (hỗ trợ định dạng TXT hoặc PDF)",
    "doc-label-upload": "📤 Tải Lên Tài Liệu Ngữ Cảnh Mới",
    "doc-label-title": "Tiêu Đề Tài Liệu",
    "doc-placeholder-title": "Ví dụ: Sách hướng dẫn sinh viên 2024",
    "doc-label-file": "Chọn Tệp Tin (PDF hoặc TXT)",
    "btn-upload": "⚡ Tải Lên & Trích Xuất",
    "doc-list-title": "📚 Danh Sách Tài Liệu Tham Chiếu Hiện Có",

    // Teacher Summarize & NER Tab
    "teacher-sum-title": "Công Cụ Trí Tuệ Nhân Tạo AI",
    "teacher-sum-desc": "Truy cập nhanh mô hình Tóm tắt văn bản DistilBART và Nhận diện Thực thể BERT NER",
  }
};

const i18n = {
  currentLang: localStorage.getItem('lang') || 'en',

  init() {
    this.applyTranslations();
    this.renderSwitchers();
  },

  setLanguage(lang) {
    if (lang !== 'en' && lang !== 'vi') return;
    this.currentLang = lang;
    localStorage.setItem('lang', lang);
    this.applyTranslations();
    this.updateSwitcherButtons();
    // Dispatch custom event for pages to update dynamically if needed
    window.dispatchEvent(new CustomEvent('languagechange', { detail: { lang } }));
  },

  applyTranslations() {
    const dict = TRANSLATIONS[this.currentLang];
    
    // Translate text contents
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const key = el.getAttribute('data-i18n');
      if (dict[key]) {
        // Keep SVGs/icons inside buttons/elements if they exist
        const iconSpan = el.querySelector('.nav-icon, .brand-icon, .role-icon, .icon, .stat-icon');
        const flagSvg = el.querySelector('.flag-icon');
        if (iconSpan) {
          // Temporarily extract icon, set text, then re-append icon
          const originalTextSpan = el.querySelector('span:not(.nav-icon):not(.role-icon):not(.brand-icon)');
          if (originalTextSpan) {
            originalTextSpan.textContent = dict[key];
          } else {
            el.textContent = dict[key];
            el.insertBefore(iconSpan, el.firstChild);
          }
        } else if (flagSvg) {
          // If it contains a flag SVG (our custom model language selector buttons)
          el.innerHTML = '';
          el.appendChild(flagSvg);
          el.appendChild(document.createTextNode(' ' + dict[key]));
        } else {
          el.textContent = dict[key];
        }
      }
    });

    // Translate placeholders
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
      const key = el.getAttribute('data-i18n-placeholder');
      if (dict[key]) {
        el.setAttribute('placeholder', dict[key]);
      }
    });
  },

  renderSwitchers() {
    // Find containers for language switcher or insert one
    document.querySelectorAll('.lang-switcher-container').forEach(container => {
      container.innerHTML = `
        <div class="lang-switcher">
          <button class="lang-btn ${this.currentLang === 'en' ? 'active' : ''}" data-lang="en">EN</button>
          <span class="lang-divider">|</span>
          <button class="lang-btn ${this.currentLang === 'vi' ? 'active' : ''}" data-lang="vi">VI</button>
        </div>
      `;

      container.querySelectorAll('.lang-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          this.setLanguage(btn.getAttribute('data-lang'));
        });
      });
    });
  },

  updateSwitcherButtons() {
    document.querySelectorAll('.lang-switcher-container').forEach(container => {
      container.querySelectorAll('.lang-btn').forEach(btn => {
        if (btn.getAttribute('data-lang') === this.currentLang) {
          btn.classList.add('active');
        } else {
          btn.classList.remove('active');
        }
      });
    });
  }
};

document.addEventListener('DOMContentLoaded', () => {
  i18n.init();
});
