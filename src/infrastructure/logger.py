import sys
from pathlib import Path
from loguru import logger
from src.infrastructure.config import config

def setup_logger():
    """
    Cấu hình hệ thống ghi log sử dụng thư viện loguru.
    Log sẽ được lưu vào file để debug, không in trực tiếp ra console của user (CLI)
    trừ khi ở mức cảnh báo/lỗi cao.
    """
    # Xoá cấu hình mặc định (ghi ra console) của loguru
    logger.remove()
    
    # Đảm bảo thư mục logs tồn tại
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Lấy log level từ config (mặc định là INFO)
    log_level = config.LOG_LEVEL.upper()
    
    # Định cấu hình ghi log ra file
    # Xoay vòng (rotation) file log mỗi khi đạt 10MB để không làm đầy ổ cứng
    logger.add(
        str(log_dir / "app.log"),
        rotation="10 MB",
        retention="1 week", # Xoá log cũ sau 1 tuần
        level=log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
    )
    
    # Thêm cấu hình log ra console nếu đang bật chế độ DEBUG
    if log_level == "DEBUG":
        logger.add(
            sys.stderr,
            level="DEBUG",
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
        )
        
    logger.info("Logger successfully initialized.")
    return logger

# Khởi tạo logger để dùng chung
app_logger = setup_logger()
