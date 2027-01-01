# IndusBench

[场景总览](https://jackwwj619.github.io/indus/) · [两层分类](https://jackwwj619.github.io/indus/taxonomy.html) · [选题与验证](https://jackwwj619.github.io/indus/selection.html) · [场景目录](https://jackwwj619.github.io/indus/catalog.html)

IndusBench 正在选题。01–23 是主选场景，24–27 是备选。每篇从一份工作委托写起，说明有什么资料、交付给谁、怎样复核，以及哪些假设需要向从业者核实。

| 工作目标 | 场景 | 举例 |
|---|---|---|
| 专业成果制作 | 01–07 | [04 软件产品多语言本地化](https://jackwwj619.github.io/indus/scenario-04.html) |
| 规划与资源调度 | 08–17 | [12 学术会议审稿人匹配](https://jackwwj619.github.io/indus/scenario-12.html)、[13 电商跨平台商品匹配](https://jackwwj619.github.io/indus/scenario-13.html) |
| 运行、诊断与控制 | 18–23 | [20 体育直播图文制作](https://jackwwj619.github.io/indus/scenario-20.html) |

## 更新网站

每篇场景的公开文稿在 `content/scenarios/`，场景编号、分类和导读在 `content/catalog.json`。四篇指南在 `content/`。修改后从仓库根目录运行以下命令，使用 Python 3.10 或更新版本。

```sh
python -m pip install -r requirements.txt
python -X utf8 build.py
python -m http.server 8000 --bind 127.0.0.1
```

生成的 HTML 和搜索索引随站点提交。每篇场景对应一个 `scenario-编号.html` 页面。旧版的 `case-*.html` 和旧稿路径给出通往同一主题的新版链接，原来合并的页面提供两篇文章的入口。

站点使用本地 Google Sans 字体和 KaTeX，许可分别见 [OFL](assets/GoogleSans-OFL.txt) 与 [MIT](assets/math/LICENSE)。文档布局参考 [FirmWorld](https://howiehwong.github.io/FirmWorld/)。
