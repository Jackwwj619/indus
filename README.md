# IndusBench

[研究概览](https://jackwwj619.github.io/indus/) · [场景目录](https://jackwwj619.github.io/indus/catalog.html) · [分类框架](https://jackwwj619.github.io/indus/taxonomy.html)

实体产业 Agent 工作场景研究稿。每个 content 目录中的 Markdown 文件对应一个独立的 HTML 页面。公开内容包括候选任务、验收思路和证据需求。样例为合成研究设计，尚未形成正式榜单。

## 更新网站

在仓库根执行以下命令。Python 3.10+。HTML 及搜索索引随站点提交。静态站点可部署到项目子路径，无需后端。

```
python -m pip install -r requirements.txt
python -X utf8 build.py
python -m http.server 8000 --bind 127.0.0.1
```

修改场景时编辑 content 下同编号的文稿。content/catalog.json 保存站点标题、研究导读、工作类别及状态。生成后检查导航、搜索索引、表格与公式。站点使用本地 Google Sans 字体和 KaTeX，许可文件分别为 [OFL](assets/GoogleSans-OFL.txt) 与 [MIT](assets/math/LICENSE)。文档布局参考 [FirmWorld](https://howiehwong.github.io/FirmWorld/)。
