# GaloisPlusPlus

[个人博客](https://yszheda.github.io/blog/)收录技术文章、音乐会随笔、读书笔记和影评。Pelican 使用 `themes/folio` 生成静态 HTML，GitHub Pages 发布。

## 本地预览

使用 Python 3.12、Node.js 22、npm 与 Make。在仓库根目录运行以下命令。

```sh
python3 -m venv env
source env/bin/activate
python -m pip install -r requirements.txt
make preview
```

在浏览器打开 <http://127.0.0.1:8000/>。首次构建会用 npm ci 安装锁定版本的 KaTeX。修改文章或主题后，在另一个激活了环境的终端运行 `make html`，然后刷新页面。按 Ctrl+C 停止服务。

## 写作和维护

- 文章放在 `content/`，保留已有文章的 Date、Slug 和 Disqus_ID。新文章可以复制现有文章的元数据格式，去掉 Disqus_ID。分类使用 tech、music、reading 或 film。发布前移除 Status 字段中的 draft。
- 图片放在 `static/images/`，由 `content/images` 符号链接接入 Pelican。使用 `![图注]({static}/images/example.png)`。跨文章链接使用 `[标题]({filename}/文件名.markdown)`，让 Pelican 处理本地路径与线上 /blog/ 前缀。
- 围栏代码块注明语言，例如 cpp、bash 或 lua。也可以在围栏内单独写一行 `--8<-- "find_texture.py"` 引入 `content/samples/` 的文件。该目录随站发布，其中的历史样本来自 Git 提交 339bfbc。
- 数学公式使用 `$2^M$`，独立公式使用上下各一行的 `$$`。Pygments 和 KaTeX 在构建时运行。图片尺寸、延迟加载、嵌入媒体链接由 `typeset.py` 处理。
- 文章页点击加载评论后才请求 Disqus。站点名在 `pelicanconf.py` 中配置，默认用文章 slug 标识讨论。已核对的旧讨论使用原 GitCafe 地址作为 Disqus_ID。这个值是讨论标识，不是读者要访问的地址。
- 页眉和浏览器图标共用 `themes/folio/static/mark.svg`。两种尺寸的 WebP 插画由浏览器按视口和像素密度选择。

## 验证与发布

```sh
make check
make publish OUTPUT=build/production
python check_site.py build/production
```

检查覆盖本地路径、图片可读性、代码与公式渲染、评论标识及首页资源大小。外部播放器、评论服务和第三方图片还需浏览器验证。抽查 LaTeX Tips、2014 年的 CUDA 矩阵乘法文章以及《有人将至》随想。

`make publish` 只生成生产版本。推送 master 后，GitHub Actions 在干净环境中构建并检查，成功后用本次构建结果更新 gh-pages。发布工具自动添加 `.nojekyll`，本次未生成的旧文件会从发布分支移除。需要保留的旧链接和资源必须能从 master 生成。不要直接修改 gh-pages。如需回退，在 master 上使用 git revert 撤销相关提交，验证后推送。

## 豆瓣书评和影评

[豆瓣评论列表](https://www.douban.com/people/63343218/reviews)中的书评、影评按豆瓣原始时间归档到 `content/reviews/`。文件名和 slug 中的编号来自原文网址。保留 Subject、Subject_URL、Review_URL 和原有剧透标记，正文配图放在 `static/images/douban/`。书评归入 reading，影评归入 film。剧评和乐评分区未纳入本次迁移。

首次核对了 22 篇书评和 15 篇影评。将渲染后的正文统一全半角、大小写，去除空白及标点，按连续 5 字和 12 字的片段与现有正文、脚注及其他候选文章比对，再人工复核段落、引文和作品。后续补录时，除检查原文编号，还应进行全文比对，尤其留意博客合篇和题名变化。

| 跳过的豆瓣原文编号 | 已有博客文章 | 原因 |
| --- | --- | --- |
| 15627355 | 《开心的日子》杂想 | 正文一致 |
| 15627292、15627304、15627309 | 《有人将至》随想 | 三篇已合入一文，含 25 张图 |
| 14852003 | 《细雪》中疾病的隐喻 | 正文一致 |
| 14015935 | 2016 年 4 月 3 日的 NT Live 文章 | 《特里斯坦与伊索尔德》制作分析大部分已见于正文和注释 5 |

封面元数据 `Cover` 取豆瓣评论编号。文章页使用 `static/images/covers/<编号>.webp`，列表使用同目录下的 `<编号>-thumb.webp`，按原比例显示。首页十张缩略图的总预算是 20 KB，独立于页面基础资源。图片取自对应的豆瓣作品条目，原有《有人将至》合篇使用第一篇的书封。《中空之地》在豆瓣没有海报，改用[陈界仁作品页](https://chenchiehjen.com/portfolio/a-field-of-non-field/)第一张剧照，出处记在 Cover_Source。

## 旧站链接

`legacy-en.txt` 记录 `gh-pages` 提交 `827fd322` 中全部 490 个旧地址，路径省略了 `en/`。构建时 `legacy_redirects.py` 为每个地址写入静态跳转页。浏览器用 `location.replace` 保留查询参数和章节锚点，禁用脚本时通过 HTML 刷新跳转，页面也提供可点击链接。

默认目标是去掉 `en/` 后的同名页面。旧首页和作者列表的第 2 至 9 页另记一篇当时排在中间的文章，每次构建按它现在所在的页码定位。若修改文章 slug、分类或标签，请同步检查旧地址的目标。不要直接删掉清单里的旧地址。

### 历史图片地址

`legacy-images.txt` 记录 `gh-pages` 提交 `1af61b77` 中 `static/images/` 下的 133 个相对路径。只维护仓库里的 `static/images/` 原图。Pelican 将图片发布到 `images/`，随后 `legacy_images.py` 仅为清单中的图片生成 `static/images/` 兼容副本，旧文章和外部网页的 `<img>` 可以直接加载。新图无需加入清单。

`make check` 和发布前的 CI 会核对清单、两套输出路径和源文件，遇到缺失、额外副本或内容不一致时终止。如果要更新旧图，请保留原有路径和文件名。
