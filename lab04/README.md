# 实验四：古诗词采集（Scrapy版）

数据1241 陈泓宇，学号112411160433。原作业仓库：<https://github.com/leojacky66/bigdata-collection-labs-112411160433>。

本实验使用教材练习站前10首唐诗，依次完成列表打印、CSV、详情JSON、MySQL入库。实际环境为 **macOS / Python 3.12.15 / Scrapy 2.20.0 / MySQL 8.4.11**，使用已有环境，没有在Windows课程Docker实测；完整过程和代码理解题见 [实验报告-Scrapy版.md](实验报告-Scrapy版.md)。

## 文件位置

```text
lab04/
├── README.md
├── 实验报告-Scrapy版.md
├── 实验核对.ipynb
├── images/                      # 各阶段真实证据图
├── evidence/                    # 原始网页、数据库计数等核对证据
├── .env.example                 # 占位配置，可提交
├── .env                         # 本地实际配置，被忽略，不提交
└── shici/                       # Terminal运行命令的位置
    ├── scrapy.cfg
    ├── data/
    │   ├── tangshi_list.csv
    │   ├── tangshi_detail.json
    │   └── tangshi_mysql.json
    ├── logs/                   # phase1.log 至 phase4.log等真实运行记录
    ├── stages/
    │   ├── phase1_tangshi.py    # 只打印名称、作者
    │   ├── phase2_tangshi.py    # 输出列表Item
    │   └── phase3_tangshi.py    # 请求详情并输出完整Item
    └── shici/
        ├── items.py
        ├── settings.py
        ├── pipelines.py
        └── spiders/tangshi.py  # 当前真正生效的爬虫
```

代码快照放在 `stages/`，不会自动切换。运行前把对应阶段复制到 `shici/spiders/tangshi.py`；第一阶段只打印，第二阶段只输出名称作者，第三、四阶段使用详情版。外层 `shici` 包含 `scrapy.cfg`，内层 `shici` 是Python包。

## 进入已有Mac环境

本机依次执行：

```bash
source '/Users/a1/Documents/课程学习/数据采集与处理/scrapy-course/.venv/bin/activate'
cd '/Users/a1/Documents/课程学习/数据采集与处理/实验四/lab04/shici'
python --version
python -m scrapy version
python -m scrapy list
```

最后一条应输出 `tangshi`。这里使用 `python -m scrapy`，使Scrapy与当前虚拟环境的Python一致。换机器时需要改成实际环境路径；不重新生成工程，不覆盖已有实验数据。

Scrapy始终在Terminal启动；`实验核对.ipynb` 只用于读取CSV、JSON、准备数据库和核对结果，不在Notebook里反复启动整个Spider。

需要打开本次Notebook时，可在 `lab04` 运行 `python 启动实验四.py`，或使用同目录下的 `启动实验四.command`。启动脚本按当前本机目录寻找已有环境，并读取本地 `.env`；换机器后应使用安装了 `requirements.txt` 依赖的Python，必要时通过 `LAB04_PYTHON` 指定路径。

## 第一阶段：列表打印

打开 `shici/settings.py`，确保只存在一份有效的 `ITEM_PIPELINES` 配置，前三阶段均为：

```python
ITEM_PIPELINES = {}
```

在外层工程目录执行：

```bash
cp stages/phase1_tangshi.py shici/spiders/tangshi.py
python -m scrapy crawl tangshi -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase1.log
```

实际结果为前10组诗名作者，第一组是“行宫 元稹”，最后一组是“哥舒歌 西鄙人”。这一阶段没有 `yield item`，因此不要求日志出现10条Item计数。

## 第二阶段：列表CSV

保持管道关闭后执行：

```bash
cp stages/phase2_tangshi.py shici/spiders/tangshi.py
python -m scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s FEED_EXPORT_ENCODING=utf-8-sig -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase2.log
```

再到Notebook运行“列表CSV核对”。实际CSV为10条、2列，顺序是 `name,author`，两列无缺失，10个诗名不重复。此命令只为CSV采用 `utf-8-sig`；`settings.py` 的全局 `FEED_EXPORT_ENCODING` 仍使用 `utf-8`。

## 第三阶段：详情JSON

仍保持管道关闭，切换到详情版：

```bash
cp stages/phase3_tangshi.py shici/spiders/tangshi.py
python -m scrapy crawl tangshi -O data/tangshi_detail.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase3.log
```

再到Notebook运行“详情JSON核对”和网页样本对照。实际JSON为10条、3个业务字段，均非空且诗名无重复；详情响应顺序可能与列表不同，应按诗名核对。正文用 `string(//div[@class='contson'])` 取得 `<br>` 前后全部文字，清洗后仍保留标点和网站的异文注释。

本次Notebook用 `urllib` 直接访问教材站时收到403（`error code: 1010`），已停止这种独立读取方式。Scrapy实时采集成功，另以curl取得本轮真实HTTP源归档，Notebook回读 `evidence/http/list.html` 与行宫、杂诗、哥舒歌的详情HTML进行对照；`provenance.json` 记录获取时间、最终URL、状态码和SHA-256。

既有归档可以检查本次保存的结果，不能证明未来新一次采集时网页仍相同。复现实验如重新采集，需同时确认站点现状并更新对应网页证据；不要把旧归档当作后续新采集的联网结果。

## 第四阶段：先准备数据库，再入库，再核对

本次连接的是Mac本机MySQL，地址为 `127.0.0.1:3306`，实验库为 `smartpark_lab`，实验账号为 `student`。课程Docker中的地址应为服务名 `mysql`，因为工作区容器的 `localhost` 指工作区容器本身；这与本机连接地址不同。

本机原先没有教学库和教学账号，本次新建了 `smartpark_lab` 和仅授权该库的 `student@localhost`，保留既有账号及其他数据库。其他机器如没有对应库或账号，应先由课程环境或数据库管理员准备，不能照抄本机准备结果，也不要重置已有账号。

公开配置只从环境变量读取密码。按 `lab04/.env.example` 的字段在本地准备 `lab04/.env`，将其中占位密码换成该机器的实际密码；不要上传 `.env`，不要把真实密码写进报告、截图或命令行。运行爬虫的Terminal在外层 `shici` 中加载：

```bash
set -a
source ../.env
set +a
```

`.env` 是本机可信的Shell配置文件，不需要把密码打印出来。Notebook也必须读取同一份本地配置或在已加载这些环境变量的进程中启动，否则Notebook与Terminal不会自动共享环境变量；按Notebook开头的配置单元操作，并检查显示的是已遮挡的连接参数。

最终阶段保持 `phase3_tangshi.py` 的详情代码，将 `shici/settings.py` 中唯一有效的管道配置改为：

```python
ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}
```

严格按以下顺序执行：

1. **Notebook：** 从开头运行导入、ROOT和本地配置单元，再运行“数据库准备”。执行 `CREATE TABLE IF NOT EXISTS`，记录当前 `before_count`，保留该内核状态。
2. **Terminal：** 确认是详情版爬虫、已启用管道和加载本地环境变量，只运行下面一轮命令，等待进程结束。
3. **Notebook：** 运行“本轮入库核对”，查看前后计数差，并比较数据库最后10条与本轮JSON的三个字段。

第四阶段需要在两个Notebook单元之间运行Terminal命令，不能直接点“全部运行”替代这三步。仅重新运行Notebook不会自动采集或新增数据库记录；如果重新执行了“数据库准备”，就要以新记录的前计数开始一轮新的爬虫运行。

```bash
python -m scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4.log
```

本次真实结果：入库前0条、入库后10条，新增10条；本轮JSON为10条完整诗词，数据库最后10条与JSON逐字段一致。四阶段日志均无ERROR或弃用警告，具体指标保存在 `evidence/metrics.json`；Notebook保留实际执行输出。

`CREATE TABLE IF NOT EXISTS` 保留已有表，代码不清表。**每次重复运行都会继续追加数据库记录；`-O` 只覆盖指定的导出文件，不清空数据库，也不执行数据库去重。** 如误运行多次，不要删除记录来凑数量，应如实记录，并重新准备一轮前计数再运行一次。内核重启后也不能把已入库后的数量倒填为旧的 `before_count`。

## 保存与提交

四阶段分别保留文件和日志，不拿最终详情文件覆盖列表阶段的证据。完成复现后应恢复详情代码及最终管道配置，使当前工程与第四阶段报告一致。

应提交工程、Notebook、CSV、两份JSON、必要日志、报告和 `images/` 证据；`.env.example` 中只保留占位密码。不要提交实际 `.env`、虚拟环境、缓存、课程数据库数据目录、无关项目或教师完整答案。

目前GitHub与学习通的提交状态以报告末尾自查为准。上传原仓库后，学习通需提交原仓库链接，不能把本地文件已完成等同于平台已提交。

## 本轮交付状态

实验代码、10条列表数据、两份完整JSON、四阶段日志、核对Notebook及10张真实截图已上传[原作业仓库的lab04目录](https://github.com/leojacky66/bigdata-collection-labs-112411160433/tree/main/lab04)。本轮MySQL从0条增加到10条，与本轮JSON逐字段一致。学习通平台尚未提交，请在相应作业处填写原仓库链接。
