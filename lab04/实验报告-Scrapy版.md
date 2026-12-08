# 实验四报告：古诗词采集（Scrapy版）

- 班级：数据1241
- 姓名：陈泓宇
- 学号：112411160433
- 实验总学时：4课时（按指导书分为四阶段，每阶段1课时）
- 第1课时实验日期：2026年12月8日
- 第2课时实验日期：2026年12月8日
- 第3课时实验日期：2026年12月8日
- 第4课时实验日期：2026年12月8日
- Python、Scrapy、MySQL实际版本：Python 3.12.15、Scrapy 2.20.0、MySQL 8.4.11。
- GitHub原作业仓库链接：<https://github.com/leojacky66/bigdata-collection-labs-112411160433>

本次按提供的《实验指导书-Scrapy版》完成前10首唐诗的四阶段采集。实际使用已有的 Mac 本机 Python 虚拟环境和本机 MySQL，没有在 Windows 课程 Docker 中运行；因此本报告的路径、数据库地址和版本记录均以本次实测环境为准，不声称已经在 Windows 上测试。

运行目录为 `/Users/a1/Documents/课程学习/数据采集与处理/实验四/lab04/shici`。下文命令中的 `python` 均指 `/Users/a1/Documents/课程学习/数据采集与处理/scrapy-course/.venv/bin/python`；已保存前三阶段爬虫快照，便于回看每一步的代码。

图中内容来自本机JupyterLab已执行的Notebook单元，保留实际代码、输出和执行序号，并标明 `实验核对.ipynb` 的单元位置、用细框提示关键代码。网页对照采用本轮真实HTTP源归档，详见第一阶段说明。

## 第一阶段：建立工程、分析列表（第1课时，单元1—3）

### 1. 环境与工程

- 启动方式：使用 Mac 已有虚拟环境，在 Terminal 通过 `python -m scrapy` 启动独立爬虫进程；数据核对放在 `实验核对.ipynb` 中。
- Terminal中实际工作目录：`/Users/a1/Documents/课程学习/数据采集与处理/实验四/lab04/shici`。
- `scrapy.cfg` 的位置：`lab04/shici/scrapy.cfg`，位于外层 `shici` 工程目录。
- 工程名与爬虫名：工程名 `shici`；爬虫名 `tangshi`。
- `scrapy list` 的结果：输出 `tangshi`。本机实际使用的等价命令为 `python -m scrapy list`。

**截图：** 版本、工程目录和爬虫名称。

![图1 环境、工程目录与爬虫名称](images/01-environment.png)

关键说明：外层 `shici` 目录包含 `scrapy.cfg`，因此要在该目录运行命令。内层同名目录是 Python 包，存放爬虫、Item、配置和管道，不应把两个目录混淆。

### 2. 网页分析与列表解析

| 目标 | HTML位置或属性 | 实际使用的XPath | 为什么这样写 |
|---|---|---|---|
| 一首诗的节点 | `div.typecont` 中每个 `span` | `//div[@class='typecont']/span`，再用 `[:10]` | 先取得各首诗的独立节点，只保留本实验要求的前10首 |
| 名称 | 当前 `span` 内 `a` 标签的文字 | `./a/text()` | 诗名在链接文字中，点号表示从当前诗词节点出发 |
| 作者 | 当前 `span` 的直接文本，位于 `a` 外的括号中 | `./text()` | 作者不在 `a` 内，取出后删除两侧英文括号 |
| 详情链接 | 当前 `span` 内 `a` 的 `href` 属性 | `./a/@href` | `@href` 读取链接属性，得到相对地址 |

- 列表页实际地址、状态或跳转：请求 `http://www.bspider.top/gushiwen/ts`，本轮日志记录一次301跳转和一次200响应；最终地址为 `http://www.bspider.top/gushiwen/ts/`，与本轮HTTP源归档记录一致。
- 本轮找到的节点数：截取前10个节点后为10，`phase1-terminal.txt` 实际打印“列表节点数：10”。这里的10是本实验处理的前10个节点，不代表整页只有10首诗。
- 为什么作者不能用 `a/text()` 提取：`a` 标签只包含诗名，作者是外层 `span` 的直接文本。例如“行宫”的链接文字是“行宫”，`a` 外才是“(元稹)”。
- 为什么字段提取用 `row.xpath()` 而不是从整张页面重新取第一条：循环中的 `row` 对应当前一首诗，名称和作者应从这个局部范围提取；每次从整张 `response` 再 `.get()` 会反复取到第一首，导致字段重复或错配。

本轮实际输出为：

```text
列表节点数： 10
行宫 元稹
登鹳雀楼 王之涣
新嫁娘词 王建
相思 王维
杂诗 王维
鹿柴 王维
竹里馆 王维
山中送别 王维
问刘十九 白居易
哥舒歌 西鄙人
```

**截图：** 一个真实HTML节点、关键XPath和10组名称作者输出。

![图2 列表HTML、XPath与第一阶段真实输出](images/02-analysis.png)

关键代码说明：`response.xpath("//div[@class='typecont']/span")[:10]` 先从整页找节点，再限制本轮范围。循环中分别用 `./a/text()` 和 `./text()` 提取同一节点的诗名、作者，删除作者括号后打印；此阶段尚未输出 Item。

本次独立核对的真实列表节点如下，来自 `evidence/http/list.html`：

```html
<span><a href="/gushiwen/ts/shiwenv_45c396367f59" target="_blank">行宫</a>(元稹)</span>
```

网页对照使用本轮另行获取的HTTP源归档。Notebook最初用 `urllib` 直接读取时收到403（响应正文为 `error code: 1010`），随后停止该读取方式；本轮Scrapy采集和curl获取原始HTML均实际成功，Notebook改为回读这些真实HTML文件。`evidence/http/provenance.json` 保留每页获取时间、最终URL、状态码和SHA-256，不把回读归档描述为Notebook实时联网200。

## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：`name`、`author`、`content`、`url`，均使用 `scrapy.Field()` 声明。
- 本阶段实际赋值的字段：`name` 和 `author`。`content` 留给详情阶段；`url` 只沿用教材声明，本实验不赋值、不导出。
- `yield item` 所在位置：第二阶段快照 `shici/stages/phase2_tangshi.py` 的 `parse()` 方法中，位于 `for row in rows` 循环内部、两项赋值之后。
- 解释 `print()` 和 `yield` 的区别：`print()` 只把内容显示到终端；`yield item` 把结构化数据交给 Scrapy，导出器或管道才能接着处理。循环里每次新建一个 `ShiciItem()`，因此各首诗拥有独立的数据对象。

**截图：** Item定义和输出代码。

![图3 Item字段与循环中的yield输出](images/03-item.png)

关键代码说明：`ShiciItem()` 根据预先声明的字段保存一首诗的数据，声明字段不代表它已经有值。将 `yield item` 放在循环里，每次交出一条记录后继续处理下一首；若在第一首使用 `return item`，函数就会提前结束。

### 2. CSV保存与回读

- 实际运行命令（在外层 `shici` 中，第二阶段代码且管道关闭）：

```bash
python -m scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s FEED_EXPORT_ENCODING=utf-8-sig -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase2.log
```

- CSV路径：`shici/data/tangshi_list.csv`。
- 编码与表头顺序：UTF-8 with BOM（`utf-8-sig`）；表头依次为 `name,author`。
- CSV回读记录数（不含表头）：10条、2列。
- 缺失数量与不同名称数量：`name` 缺失0，`author` 缺失0；不同名称10个，无重复诗名。
- `phase2.log` 的 `item_scraped_count`：10，同时记录 `Stored csv feed (10 items)`，结束原因为 `finished`。

| 样本 | 诗名 | 作者 | 与网页是否一致 | 差异与处理 |
|---|---|---|---|---|
| 第一条（第1条） | 行宫 | 元稹 | 与本轮列表HTML归档一致 | 没有字段差异，作者括号已去除 |
| 中间一条（第5条） | 杂诗 | 王维 | 与本轮列表HTML归档一致 | 没有字段差异 |
| 最后一条（第10条） | 哥舒歌 | 西鄙人 | 与本轮列表HTML归档一致 | 没有字段差异 |

**截图：** 实际表头、pandas回读结果及统计。

![图4 CSV表头、回读数据与统计](images/04-csv.png)

关键代码说明：CSV由 Scrapy 的 Feed 导出器生成，pandas 的 `read_csv()` 只负责读取和核对。`isna()` 检查缺失值，`nunique()` 统计不同诗名；CSV这一轮单独使用 `utf-8-sig`，全局仍保留 `utf-8` 供JSON使用。

## 第三阶段：详情请求与正文（第3课时，单元7—9）

### 1. 请求与数据传递

- 一条真实相对链接：“行宫”的 `href` 为 `/gushiwen/ts/shiwenv_45c396367f59`。
- 补全后的实际请求地址：`http://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59`，与本轮详情HTML归档记录一致。
- Request中meta的键名和保存的对象：键名为自定义的 `kk`，值为当前诗词的 `ShiciItem`，其中已经保存名称和作者。
- callback指定的方法：`self.parse_detail`。
- 接收Item的位置：`parse_detail()` 开头的 `item = response.meta["kk"]`。
- 为什么callback后面不加括号：这里要把函数本身交给 Scrapy，等详情响应到达后再调用；加括号会立即执行函数，而且此时还没有对应的详情响应参数。
- 为什么不能用一个全局变量保存“当前诗名”：多个详情请求异步执行，响应可能不按列表顺序回来，全局变量会被后面的循环覆盖。把每首诗的独立 Item 放进它自己的 `meta`，才能保持对应关系。
- 本阶段在哪里输出完整Item，列表回调中原有的 `yield item` 怎样处理：列表 `parse()` 只 `yield scrapy.Request(...)`；完整 Item 只在 `parse_detail()` 末尾 `yield item` 一次，已删除第二阶段列表回调里的 `yield item`。

**截图：** 发出Request、传递meta、接收meta及输出Item的代码。

![图5 详情Request、meta与回调](images/05-request.png)

关键代码说明：列表回调先填写名称、作者，再用 `meta={"kk": item}` 让详情请求携带这首诗的对象。`parse_detail()` 用相同键取回对象，补上正文后才输出，避免同时导出缺正文的列表记录和完整记录。

### 2. 正文与JSON核对

- 正文XPath：`string(//div[@class='contson'])`。
- 使用 `string(...)` 的原因：它取得正文容器及后代节点的全部文字；直接取 `text()` 后 `.get()` 只能拿到第一个文本片段，可能丢掉 `<br>` 后的诗句。
- 正文清洗去掉哪些字符，保留哪些内容：使用 `.replace("\n", "").replace(" ", "")` 删除换行符和普通空格；保留诗句汉字、标点以及网站提供的异文注释。
- JSON路径：`shici/data/tangshi_detail.json`，使用UTF-8导出。
- 实际记录数、缺失数、不同名称数量：10条、3个业务字段；`name`、`author`、`content` 各缺失0，正文空字符串0，不同名称10个。
- 日志结果：`phase3.log` 的 `item_scraped_count` 为10；共11次200响应（列表页1次、详情页10次），另有列表地址的一次301跳转，结束原因为 `finished`。

| 诗名 | 作者是否正确 | 正文是否完整 | `<br>`前后诗句是否都保留 | 差异与处理 |
|---|---|---|---|---|
| 行宫 | 是，元稹与列表HTML归档一致 | 是，与本轮详情HTML归档的完整正文一致 | 是，保留“白头宫女在，闲坐说玄宗。” | 无差异；只删除换行和普通空格 |
| 自选：杂诗 | 是，王维与列表HTML归档一致 | 是，与本轮详情HTML归档的完整正文一致 | 是，保留“来日绮窗前，寒梅著花未？” | 无差异；没有手工补写正文 |
| 自选：哥舒歌 | 是，西鄙人与列表HTML归档一致 | 是，与本轮详情HTML归档的完整正文一致 | 是，保留“至今窥牧马，不敢过临洮。” | 无差异；标点均保留 |

JSON首条为“哥舒歌”，末条为“行宫”，与列表顺序不同。这是详情响应完成顺序不同造成的，因此核对时按诗名定位，不按JSON的行号猜测诗词。

三份详情HTML均实际包含一个 `<br>`，清洗后的容器文字与采集JSON一致。此外，JSON中的“山中送别”仍保留“(明年一作：年年)”异文注释，没有因清洗将其删除。

**截图：** 正文HTML、解析代码、统计和3首诗的网页与结果对照。

![图6 JSON统计、正文XPath与清洗代码](images/06-json.png)

![图7 三首诗的HTML与实际采集正文对照](images/07-samples.png)

关键代码说明：`string(...)` 负责跨过 `<br>` 取得全部正文，后续清洗只去除本实验指定的换行和空格。核对时同时检查10条、字段非空、诗名无重复，并抽查前后两联及异文注释，避免把“有10条”当成“正文完整”的唯一依据。

## 第四阶段：MySQL入库与验证（第4课时，单元10—13）

### 1. 连接与建表

| 参数 | 实际值（密码打码） | 含义 |
|---|---|---|
| host | `127.0.0.1` | 本次 Mac 本机MySQL的回环地址 |
| port | `3306` | 本机MySQL端口 |
| user | `student` | 本次新建、仅授权课程库的实验账号 |
| password | `******` | 仅由本地 `.env` 提供，不写入公开报告或代码 |
| database | `smartpark_lab` | 本次创建的课程实验库 |

- 为什么host使用服务名而不是localhost：这一题针对指导书的课程Docker。工作区和MySQL位于不同容器，工作区里的 `localhost` 指工作区容器自身，应通过Docker网络服务名 `mysql` 连接数据库。本次两个进程都在Mac本机，因此实际用 `127.0.0.1`；不能把Docker服务名直接照抄到本机配置中。
- 建表执行结果；已有表是否保留：本机原先没有 `smartpark_lab`，也没有 `student` 教学账号，已用现有管理员权限新建课程库和 `student@localhost`，仅授权该库，没有重置原有账号或清除其他数据库。Notebook中的 `CREATE TABLE IF NOT EXISTS tangshi` 实际执行成功，表结构为自增主键及三个非空业务字段；本轮入库前为0条。该语句用于保留已存在的同名表，本次没有删除表或清空历史数据。
- 表中id的作用：`id INT PRIMARY KEY AUTO_INCREMENT` 为每条记录自动生成主键，INSERT只填写三个业务字段。主键用于区分每条存储记录，不会根据诗名自动去重。

**截图：** 配置（密码打码）、建表及本轮入库前条数。

![图8 连接配置、建表与本轮入库前计数](images/08-db-prepare.png)

关键代码说明：Notebook从 `settings.py` 读取与爬虫相同的配置，再通过 `pymysql.connect(**db_params)` 连接。建表之后先 `SELECT COUNT(*)` 保存本轮前计数，随后才运行爬虫，不能拿入库后的数字倒填入库前数量。

### 2. 管道与字段对应

- 连接在哪个方法建立：`MySQLPipeline.open_spider()`，启动时建立一次数据库连接和游标。
- 单条数据在哪个方法处理：`process_item(self, item)`，每收到一条完整Item就执行一次INSERT并提交。
- 管道类怎样在settings.py中启用：最终阶段将唯一的有效配置改为 `ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}`。前三阶段使用空字典关闭管道；300表示管道执行顺序，不是采集条数。
- `commit()` 和 `return item` 分别有什么作用：`commit()` 把本条INSERT事务提交保存到MySQL；`return item` 把这条数据交回Scrapy，让后续处理及JSON导出继续使用。
- 本机版本的接口处理：实际使用Scrapy 2.20.0，由 `from_crawler()` 保存 `crawler.settings`，管道的启动、处理、关闭方法不再接收已弃用的 `spider` 参数。业务过程仍是启动时连接、逐条入库并提交、结束时关闭资源。

| SQL列名（按顺序） | 对应Item键 | 对应values中第几个值 |
|---|---|---|
| name | `item["name"]` | 第1个 |
| author | `item["author"]` | 第2个 |
| content | `item["content"]` | 第3个 |

实际参数化语句为：

```python
values = (item["name"], item["author"], item["content"])
sql = "INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)"
self.db_cur.execute(sql, values)
self.db_conn.commit()
return item
```

**截图：** 管道代码、参数化SQL及启用配置。

![图9 MySQLPipeline、参数化SQL和启用配置](images/09-pipeline.png)

关键代码说明：列名、三个 `%s` 和 `values` 的字段顺序一一对应，值由数据库驱动绑定，不使用字符串拼接来生成诗词SQL。每条记录执行后立即提交，再返回Item，所以同一次爬取可以同时入库并导出JSON。

### 3. 本轮入库核对

- 本轮实际运行命令（最终详情代码，管道已启用，已先运行Notebook“数据库准备”）：

```bash
python -m scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4.log
```

- 入库前条数：0条，来自爬虫启动前Notebook记录的 `before_count`。
- 入库后条数：10条，来自同一轮结束后的实际查询。
- 本轮新增条数：`10 - 0 = 10` 条。
- 本轮JSON路径和条数：`shici/data/tangshi_mysql.json`，实际10条，名称、作者、正文均有值。
- 最后10条数据库记录与JSON是否逐字段一致：一致。实际查询10条，按 `(name, author, content)` 组成元组并排序比较通过，`evidence/metrics.json` 的 `fields_match` 为 `true`。
- 是否出现ERROR或弃用警告，分别怎样处理：本轮 `phase4.log` 的ERROR为0、弃用警告为0，`item_scraped_count` 为10，记录 `Stored json feed (10 items)`，结束原因为 `finished`。四阶段日志扫描均为ERROR 0、弃用警告0；本机管道已使用不带 `spider` 参数的接口。
- 若误运行多次、站点变化或未达到10条，如实说明：第四阶段入库只实际运行一轮，本轮新增10条，没有为修正正文核对而再次启动入库爬虫，也没有清表。网页核对的403及处理过程见下方问题记录。

**截图：** 前后计数与逐字段比较结果。

![图10 本轮前后计数、JSON条数和逐字段比较](images/10-db-verify.png)

关键代码说明：先用 `after_count - before_count` 验证本轮新增数量，再把数据库最后10条和本轮JSON都组成 `(name, author, content)` 元组，排序后比较。排序消除异步响应顺序的影响，三个字段仍须逐项相等；这一比较要求记录前计数后只运行一轮，期间没有其他程序往该表写入。

## 四个代码理解题

1. **问题：找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。**

   **答案：** `rows = response.xpath("//div[@class='typecont']/span")[:10]` 在整张列表响应中找到诗词节点并保留前10个；循环中 `row.xpath("./a/text()").get()` 取当前诗名，`row.xpath("./text()").get()` 取当前作者。`response` 代表整页，`row` 代表其中一首诗，局部提取才能让名称与作者一一对应；作者在链接外，所以不能用取诗名的XPath取作者。

2. **问题：找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。**

   **答案：** 列表回调先创建当前 `ShiciItem`，填入名称作者，再用 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)` 发请求。详情回调通过 `item = response.meta["kk"]` 取回对应Item，补入 `content`，在 `parse_detail()` 末尾 `yield item`；列表回调不再直接输出Item。每个请求携带自己的对象，响应先后变化也不会把不同诗词混在一起。

3. **问题：找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。**

   **答案：** 正文代码为 `response.xpath("string(//div[@class='contson'])").get()`，清洗为 `content.replace("\n", "").replace(" ", "")`。`string(...)` 取得容器内完整文本，包含 `<br>` 后内容；核对时按诗名对照原HTML和JSON，检查“行宫”的“白头宫女在，闲坐说玄宗。”等后两句，并保留“山中送别”的异文注释，不能只看记录数判断正文完整。

4. **问题：找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。**

   **答案：** `INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)` 的三个位置依次对应 `values = (item["name"], item["author"], item["content"])`；`execute(sql, values)` 执行后调用 `commit()` 保存。当前表只对自增 `id` 设主键，没有对诗名设置唯一限制，Scrapy单次请求去重也不负责多轮数据库去重，因此再运行会继续追加记录。`-O` 只覆盖指定的CSV或JSON文件，不会清空MySQL表。

## 问题处理与AI使用

| 实际问题或报错 | 定位证据 | 修改位置与原因 | 重新验证结果 |
|---|---|---|---|
| 指导书使用Windows课程Docker，实际机器为Mac本机环境 | 实际日志显示 `macOS-15.3-arm64`、Python 3.12.15、Scrapy 2.20.0；本机MySQL为8.4.11 | 使用已有虚拟环境，以 `python -m scrapy` 启动；数据库地址改为本机 `127.0.0.1` | 四阶段实际采集和文件核对通过，数据库本轮新增10条 |
| 本机缺少指导书中的教学库和student账号 | 本机数据库与账号检查结果：原先只有既有root，没有 `smartpark_lab` 或 `student` | 通过既有管理员权限新建课程库和仅限该库的 `student@localhost`；保留其他账号和数据库 | 使用实验账号建表、插入10条成功，与JSON逐字段一致 |
| 教材旧管道接口在新版Scrapy下可能产生弃用警告 | 指导书提示新版可能警告；本次实际版本为2.20.0 | `pipelines.py` 使用 `from_crawler()` 读取设置，方法不再接收已弃用的 `spider` 参数 | 本次四阶段日志的弃用警告均为0，没有把潜在问题说成已经出现的报错 |
| 数据库密码不适合出现在公开作业仓库中 | 原模板要求在配置中填写连接信息，仓库需要公开分享 | `settings.py` 只读环境变量；实际密码只保留在被忽略的 `.env`，`.env.example` 使用占位值 | 公开提交副本隐私检查已通过，不含实际密码或认证令牌，未包含 `.env` 和运行缓存 |
| Notebook用urllib独立读取网页时返回403 | HTTP 403，响应正文 `error code: 1010`；Scrapy日志和curl源归档实际为200 | 停止urllib直接读取；Notebook改读本轮curl成功取得的 `evidence/http` 原始HTML，保留时间、URL、状态及SHA-256 | 列表三组样本与三首完整正文可与真实归档对照，不把离线回读冒充实时联网成功 |
| 首次统计br时包含了页面推荐诗词的正文容器 | 用整页 `//div[@class='contson']//br` 时三页分别得到43、20、4，与目标诗的HTML不符 | 核对单元改为 `(//div[@class='contson'])[1]//br`，只统计目标诗正文；不修改实际采集内容 | 三首目标诗的br均为1，正文对照仍一致；只重做核对，没有再次入库 |
| 详情JSON顺序与列表顺序不同 | 第三阶段JSON首条为哥舒歌、末条为行宫，列表首条为行宫 | 不强行修改采集结果；网页抽查按诗名，数据库比较按同字段顺序组成元组后排序 | 保留10个不同诗名，避免把顺序变化误判为错配 |

- 是否使用AI；用于哪些位置：使用了AI助手（Codex），协助阅读指导书、补全XPath与Scrapy代码、适配本机环境和新版管道接口、执行真实采集、整理核对Notebook、报告和证据。代码与文字均接受了AI辅助，不将其说成完全独立完成。
- 对AI建议怎样进行网页、代码或数据核对：依据本轮HTTP源归档确认列表字段和正文容器；保留四阶段代码、运行日志和实际导出文件；分别统计条数、字段缺失和不同诗名，并用网页样本及数据库与JSON逐字段比较检验结果。采集业务仍全部由Scrapy实时执行，归档只用于本轮独立核对，没有用AI生成的诗词替代网站采集数据；尚未完成的核对不提前写成成功。

## 提交自查

- [x] 四阶段代码已补全，工程文件已保存。
- [x] CSV、两份JSON和必要日志完整。
- [x] Notebook保留真实统计与核对输出，未用手工数据冒充结果。
- [x] 截图与四阶段对应，解释了关键代码。
- [x] 保留已有数据库数据，没有清表凑数量。
- [x] 密码与认证信息已遮挡，未混入教师答案和无关文件。
- [x] 上传到原GitHub作业仓库。
- [ ] 向学习通提交原仓库链接。

未完成项及原因：四阶段代码、采集数据、MySQL核对、报告和10张真实截图均已完成，并已上传原GitHub仓库的 `lab04` 目录。学习通平台提交尚未执行；请在本次作业处提交下方原仓库链接，不能把GitHub上传等同于学习通已交作业。

- [GitHub实验四报告](https://github.com/leojacky66/bigdata-collection-labs-112411160433/blob/main/lab04/实验报告-Scrapy版.md)
- 学习通应提交的原仓库链接：<https://github.com/leojacky66/bigdata-collection-labs-112411160433>
