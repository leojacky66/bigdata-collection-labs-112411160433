import scrapy
from shici.items import ShiciItem


class TangshiSpider(scrapy.Spider):
    name = "tangshi"
    allowed_domains = ["www.bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts"]

    def parse(self, response):
        rows = response.xpath("//div[@class='typecont']/span")[:10]
        for row in rows:
            item = ShiciItem()
            item["name"] = row.xpath("./a/text()").get()
            author = row.xpath("./text()").get()
            if author is not None:
                author = author.replace("(", "").replace(")", "")
            item["author"] = author

            # 按教材方式，将当前诗词的相对href补全为详情地址。
            url = row.xpath("./a/@href").get()
            url = "http://www.bspider.top" + url

            # 每个请求携带自己的Item，响应顺序变化也能正确对应。
            yield scrapy.Request(
                url,
                meta={"kk": item},
                callback=self.parse_detail,
            )

    def parse_detail(self, response):
        item = response.meta["kk"]
        # string取得整个正文容器的文字，包括br之后的诗句。
        content = response.xpath("string(//div[@class='contson'])").get()
        if content is not None:
            # 沿用教材清洗方式，保留诗句标点和网站异文注释。
            content = content.replace("\n", "").replace(" ", "")
            item["content"] = content
        yield item
