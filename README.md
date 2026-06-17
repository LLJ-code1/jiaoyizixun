# jiaoyizixun

本项目用于沉淀可进入投资复盘的观点素材，并把多来源观点整理成可检索、可验证、可周度清算的 Markdown 工作流。第一版只接入四类来源：

- 内部月报 / 内部观点
- 微信公众号宏观框架
- 董小姐观点
- 格隆汇文字 / 视频观点

核心原则：各来源项目先完成自己的原有输出，然后额外生成一张“投资素材卡”。本项目只读取素材卡，不直接读取交易记录、宏观日报 Excel 或未入卡原文。

## 目录结构

```text
jiaoyizixun/
├── README.md
├── 00_案例清单.md
├── 提示词套件.md
├── 素材索引.md
├── 原始资料说明.md
├── pyproject.toml
├── templates/
│   └── 素材卡模板.md
├── scripts/
│   └── material_workflow.py
├── tests/
│   └── test_material_workflow.py
├── 项目文档/
│   └── 运行日志.md
├── 内部观点/
├── 微信公众号宏观/
├── 董小姐/
├── 格隆汇/
└── 周度清算/
```

## 工作流

1. 各来源项目先完成自己的原有输出。
2. 再按 `提示词套件.md` 额外生成一张投资素材卡。
3. 素材卡放入对应来源目录。
4. 运行脚本更新索引和清算：

```bash
cd /Users/a123/Downloads/jiaoyizixun
python3 scripts/material_workflow.py \
  --root /Users/a123/Downloads/jiaoyizixun \
  --start-date 2026-05-16 \
  --end-date 2026-06-15
```
5. 跑完后更新 `项目文档/运行日志.md`，记录执行时间、覆盖日期区间、素材卡数量和产物文件。下次继续前先看运行日志，避免重复清算同一区间。

## 验证

```bash
cd /Users/a123/Downloads/jiaoyizixun
python3 -m unittest discover -s tests -v
```

## 公开仓库边界

本仓库当前同步到公开 GitHub 仓库。原始 PDF、DOCX、TXT 转录稿和未整理原文不提交，详见 `原始资料说明.md`。

## 边界

- 本库只做观点清算和投资素材沉淀。
- 不接入宏观日报 Excel。
- 不接入交易记录。
- 不输出自动交易指令。
- 周度清算只引用已经进入素材卡的内容。
