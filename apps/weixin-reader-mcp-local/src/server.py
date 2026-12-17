"""MCP服务器主入口"""

import sys
from pathlib import Path

# 添加src目录到Python路径，支持直接运行
if __name__ == "__main__":
    src_dir = Path(__file__).parent
    if str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))

from fastmcp import FastMCP
import logging
from urllib.parse import urlsplit

# 支持相对导入和绝对导入
try:
    from .scraper import WeixinScraper
except ImportError:
    from scraper import WeixinScraper

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 初始化MCP服务
mcp = FastMCP("weixin-reader")

# 初始化爬虫（全局单例）
scraper = WeixinScraper()


@mcp.tool()
async def read_weixin_article(url: str) -> dict:
    """
    读取微信公众号文章内容

    Args:
        url: 微信文章URL，格式: https://mp.weixin.qq.com/s/xxx

    Returns:
        dict: {
            "success": bool,
            "title": str,
            "author": str,
            "publish_time": str,
            "content": str,
            "error": str | None
        }
    """
    try:
        parsed_url = urlsplit(url)
        valid = (parsed_url.scheme == "https" and parsed_url.hostname == "mp.weixin.qq.com"
                 and parsed_url.username is None and parsed_url.password is None
                 and parsed_url.port in (None, 443)
                 and (parsed_url.path == "/s" or parsed_url.path.startswith("/s/")))
    except (ValueError, TypeError, AttributeError):
        valid = False
    if not valid:
        return {"success": False, "code": "invalid_url",
                "error": "请提供有效的微信公众号 HTTPS 文章地址，检查域名、路径和端口。"}
    try:
        logger.info("开始读取微信公众号文章")
        result = await scraper.fetch_article(url)
        if not result.get("success"):
            result.setdefault("code", "fetch_failed")
        return result
    except TimeoutError:
        return {"success": False, "code": "timeout", "error": "读取超时，请稍后重试。"}
    except Exception as exc:
        logger.error("文章读取失败 (%s)", type(exc).__name__)
        return {"success": False, "code": "fetch_failed", "error": "文章读取失败，请检查本地读取服务。"}


# 清理函数
async def cleanup():
    """清理资源"""
    await scraper.cleanup()


if __name__ == "__main__":
    # 启动MCP服务器
    import asyncio
    try:
        mcp.run()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        asyncio.run(cleanup())

