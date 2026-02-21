"""
日志工具
"""
import sys
from pathlib import Path
from loguru import logger
from config.settings import settings


def setup_logger():
    """配置日志器"""
    # 移除默认处理器
    logger.remove()
    
    # 控制台输出
    logger.add(
        sys.stdout,
        level=settings.LOG_LEVEL,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        colorize=True
    )
    
    # 文件输出
    log_file = settings.DATA_DIR / "logs" / "wisdom_advisor_{time:YYYY-MM-DD}.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    logger.add(
        str(log_file),
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation="00:00",
        retention="30 days",
        compression="zip"
    )
    
    return logger


# 初始化日志器
logger = setup_logger()
