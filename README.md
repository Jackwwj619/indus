# IndusBench

[研究概览](https://jackwwj619.github.io/indus/) · [场景目录](https://jackwwj619.github.io/indus/catalog.html) · [分类框架](https://jackwwj619.github.io/indus/taxonomy.html)

19 个候选场景对应 24 份工单。合并的五组各有一份共同委托，保留各自的行业条件和原编号。每份具体工单按七节展开，从工单和输入资料写到复核、评分、待核实的问题和参考资料。公开算例用于讨论设计。实际的岗位需求与验收办法仍需从业者核实。

`content/` 下每份 Markdown 对应一个独立网页。

## 更新网站

在仓库根执行以下命令。Python 3.10+。HTML 及搜索索引随站点提交。静态站点可部署到项目子路径，无需后端。

```
python -m pip install -r requirements.txt
python -X utf8 build.py
python -m http.server 8000 --bind 127.0.0.1
```

合并场景的文件名使用两个原编号，如 `content/03-07.md`。原来的单份工单文件和地址保持不变。`groups` 排列场景入口，`comparisons` 描述合并项，`entries` 保存工单。content/catalog.json 保存场景标题、从业者问题、工作类别及交付方式。生成后检查导航、搜索索引、表格与公式。站点使用本地 Google Sans 字体和 KaTeX，许可文件分别为 [OFL](assets/GoogleSans-OFL.txt) 与 [MIT](assets/math/LICENSE)。文档布局参考 [FirmWorld](https://howiehwong.github.io/FirmWorld/)。
