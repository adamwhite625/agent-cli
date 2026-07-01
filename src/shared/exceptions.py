"""
Chứa các Custom Exception (Lỗi tuỳ chỉnh) dùng chung cho toàn bộ dự án.
Việc tạo các Exception riêng giúp việc bắt lỗi (try-except) chính xác hơn thay vì dùng Exception chung chung.
"""

class VoiceCLIError(Exception):
    """Lớp Exception gốc cho toàn bộ ứng dụng."""
    pass

class ConfigurationError(VoiceCLIError):
    """Lỗi xảy ra khi đọc hoặc xác thực cấu hình (thiếu biến môi trường, sai format)."""
    pass

class LLMConnectionError(VoiceCLIError):
    """Lỗi xảy ra khi không thể kết nối tới LLM Provider (timeout, sai API key)."""
    pass
