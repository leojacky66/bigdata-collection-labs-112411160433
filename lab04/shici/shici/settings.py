import os


BOT_NAME = "shici"
SPIDER_MODULES = ["shici.spiders"]
NEWSPIDER_MODULE = "shici.spiders"

# 前三个阶段关闭入库。第四阶段将本项改为：
# ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}
ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}

# 仅沿用本次课堂指定练习站的配置。
ROBOTSTXT_OBEY = False
LOG_LEVEL = "INFO"
FEED_EXPORT_ENCODING = "utf-8"
DOWNLOAD_DELAY = 0.3
CONCURRENT_REQUESTS_PER_DOMAIN = 2

# 读取当前进程环境变量，不在工程中保存实际密码。
# 本机运行默认127.0.0.1；课程Docker内运行时将MYSQL_DB_HOST设为mysql。
MYSQL_DB_HOST = os.environ.get("MYSQL_DB_HOST", "127.0.0.1")
MYSQL_DB_PORT = int(os.environ.get("MYSQL_DB_PORT", "3306"))
MYSQL_DB_USER = os.environ.get("MYSQL_DB_USER", "student")
MYSQL_DB_PASSWORD = os.environ.get("MYSQL_DB_PASSWORD", "")
MYSQL_DB_NAME = os.environ.get("MYSQL_DB_NAME", "smartpark_lab")
