import scrapy


class ShiciItem(scrapy.Item):
    name = scrapy.Field()
    author = scrapy.Field()
    content = scrapy.Field()
    # 沿用教材声明；本实验不填入、不导出url。
    url = scrapy.Field()
