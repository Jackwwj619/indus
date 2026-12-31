# IndusBench

[研究概览](https://jackwwj619.github.io/indus/) · [场景目录](https://jackwwj619.github.io/indus/catalog.html) · [分类框架](https://jackwwj619.github.io/indus/taxonomy.html)

收集了 24 个候选工作场景，一次交付和在线值守各 12 个。每篇按七节展开，从工单和输入资料写到复核、评分、待核实的问题和参考资料。公开算例用于讨论设计。实际的岗位需求与验收办法仍需从业者核实。

`content/` 下每份 Markdown 对应一个独立网页。

## 更新网站

在仓库根执行以下命令。Python 3.10+。HTML 及搜索索引随站点提交。静态站点可部署到项目子路径，无需后端。

```
python -m pip install -r requirements.txt
python -X utf8 build.py
python -m http.server 8000 --bind 127.0.0.1
```

修改场景时编辑 content 下同编号的文稿。content/catalog.json 保存场景标题、从业者问题、工作类别及交付方式。生成后检查导航、搜索索引、表格与公式。站点使用本地 Google Sans 字体和 KaTeX，许可文件分别为 [OFL](assets/GoogleSans-OFL.txt) 与 [MIT](assets/math/LICENSE)。文档布局参考 [FirmWorld](https://howiehwong.github.io/FirmWorld/)。
