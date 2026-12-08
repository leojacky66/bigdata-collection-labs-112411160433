import scrapy


class TangshiSpider(scrapy.Spider):
    name = "tangshi"
    allowed_domains = ["www.bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts"]

    def parse(self, response):
        # 整张列表页定位诗词节点，本实验仅采集前10首。
        rows = response.xpath("//div[@class='typecont']/span")[:10]
        print("列表节点数：", len(rows))

        for row in rows:
            # 在当前诗词的row内部取值，作者位于a标签外。
            name = row.xpath("./a/text()").get()
            author = row.xpath("./text()").get()
            if author is not None:
                author = author.replace("(", "").replace(")", "")
            print(name, author)
