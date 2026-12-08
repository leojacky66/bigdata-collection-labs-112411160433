import pymysql


class MySQLPipeline:
    def __init__(self, settings):
        self.settings = settings
        self.db_conn = None
        self.db_cur = None

    @classmethod
    def from_crawler(cls, crawler):
        # 保留设置，使用当前Scrapy不带spider参数的管道接口。
        return cls(crawler.settings)

    def open_spider(self):
        # 启动时只建立一次连接，不为每首诗重新连接。
        self.db_conn = pymysql.connect(
            host=self.settings.get("MYSQL_DB_HOST"),
            port=self.settings.getint("MYSQL_DB_PORT"),
            db=self.settings.get("MYSQL_DB_NAME"),
            user=self.settings.get("MYSQL_DB_USER"),
            password=self.settings.get("MYSQL_DB_PASSWORD"),
            charset="utf8mb4",
        )
        try:
            self.db_cur = self.db_conn.cursor()
        except Exception:
            self.db_conn.close()
            self.db_conn = None
            raise

    def process_item(self, item):
        # 列、占位符和元组字段一一对应，逐条插入并提交。
        values = (item["name"], item["author"], item["content"])
        sql = "INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)"
        self.db_cur.execute(sql, values)
        self.db_conn.commit()
        return item

    def close_spider(self):
        # 即使游标关闭异常，也仍尝试关闭连接；兼顾启动失败情况。
        try:
            if self.db_cur is not None:
                self.db_cur.close()
        finally:
            if self.db_conn is not None:
                self.db_conn.close()
