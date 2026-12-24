# GaloisPlusPlus

[个人博客](https://yszheda.github.io/blog/)收录技术文章、音乐会随笔和读书笔记。Pelican 生成静态 HTML，GitHub Pages 发布。当前主题是 `themes/folio`，旧主题保留供查阅。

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

- 文章放在 `content/`，保留已有文章的 Date、Slug 和 Disqus_ID。新文章可以复制现有文章的元数据格式，去掉 Disqus_ID。分类使用 tech、music 或 reading。发布前移除 Status 字段中的 draft。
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

推送 master 后，GitHub Actions 在干净环境中构建并检查，成功后发布至 gh-pages。不要直接修改生成的页面。如需回退，在 master 上使用 git revert 撤销相关提交，验证后推送。保留旧站资源的发布策略可能会留下已经删除的旧页面，撤稿时还需检查 gh-pages。
