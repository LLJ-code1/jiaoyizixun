from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable


REQUIRED_SECTIONS = [
    "元信息",
    "层级与资产",
    "可证伪观点",
    "传导链",
    "反证条件",
    "跟踪变量",
    "一句话可转述",
    "证据摘录",
]


@dataclass(frozen=True)
class MaterialCard:
    path: Path
    relative_path: str
    title: str
    source: str
    card_date: str
    original: str
    author: str
    source_type: str
    evidence_status: str
    layer: str
    asset: str
    topic: str
    falsifiable_views: list[str]
    chain: dict[str, str]
    disconfirming_conditions: list[str]
    tracking_variables: list[str]
    one_liner: str
    evidence_quotes: list[str]


def _sections(markdown: str) -> dict[str, str]:
    matches = list(re.finditer(r"^##\s+(.+?)\s*$", markdown, flags=re.MULTILINE))
    sections: dict[str, str] = {}
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(markdown)
        sections[match.group(1).strip()] = markdown[start:end].strip()
    return sections


def _title(markdown: str) -> str:
    match = re.search(r"^#\s+(.+?)\s*$", markdown, flags=re.MULTILINE)
    return match.group(1).strip() if match else ""


def _bullets(block: str) -> list[str]:
    lines = []
    for raw_line in block.splitlines():
        line = raw_line.strip()
        if line.startswith("- "):
            lines.append(line[2:].strip())
    return lines


def _field(block: str, name: str) -> str:
    pattern = rf"^-\s*{re.escape(name)}[：:]\s*(.*?)\s*$"
    match = re.search(pattern, block, flags=re.MULTILINE)
    return match.group(1).strip() if match else ""


def _chain(block: str) -> dict[str, str]:
    return {
        "宏观锚": _field(block, "宏观锚"),
        "中观映射": _field(block, "中观映射"),
        "资金行为": _field(block, "资金行为"),
    }


def validate_material_card(markdown: str) -> list[str]:
    errors: list[str] = []
    sections = _sections(markdown)
    for section in REQUIRED_SECTIONS:
        if section not in sections:
            errors.append(f"missing section: {section}")

    meta = sections.get("元信息", "")
    for field in ["来源", "日期", "原始文件", "作者", "来源类型", "证据状态"]:
        if not _field(meta, field):
            errors.append(f"missing meta field: {field}")

    classification = sections.get("层级与资产", "")
    for field in ["层级", "资产", "主题"]:
        if not _field(classification, field):
            errors.append(f"missing classification field: {field}")

    if "可证伪观点" in sections and not _bullets(sections["可证伪观点"]):
        errors.append("missing falsifiable view bullet")
    if "证据摘录" in sections and not sections["证据摘录"].strip():
        errors.append("missing evidence quote")
    return errors


def parse_material_card(path: Path, root: Path) -> MaterialCard:
    markdown = path.read_text(encoding="utf-8")
    errors = validate_material_card(markdown)
    if errors:
        raise ValueError(f"{path}: {'; '.join(errors)}")

    sections = _sections(markdown)
    meta = sections["元信息"]
    classification = sections["层级与资产"]
    return MaterialCard(
        path=path,
        relative_path=str(path.relative_to(root)),
        title=_title(markdown),
        source=_field(meta, "来源"),
        card_date=_field(meta, "日期"),
        original=_field(meta, "原始文件"),
        author=_field(meta, "作者"),
        source_type=_field(meta, "来源类型"),
        evidence_status=_field(meta, "证据状态"),
        layer=_field(classification, "层级"),
        asset=_field(classification, "资产"),
        topic=_field(classification, "主题"),
        falsifiable_views=_bullets(sections["可证伪观点"]),
        chain=_chain(sections["传导链"]),
        disconfirming_conditions=_bullets(sections["反证条件"]),
        tracking_variables=_bullets(sections["跟踪变量"]),
        one_liner=sections["一句话可转述"].strip(),
        evidence_quotes=_bullets(sections["证据摘录"]) or [sections["证据摘录"].strip()],
    )


def discover_cards(root: Path) -> list[MaterialCard]:
    cards = []
    for path in sorted(root.glob("*/*_素材卡.md")):
        if path.parts[-2] in {"周度清算", "templates", "scripts", "tests"}:
            continue
        cards.append(parse_material_card(path, root))
    return cards


def build_index(cards: Iterable[MaterialCard]) -> str:
    today = date.today().isoformat()
    lines = [
        "# 投资素材索引",
        "",
        f"更新日期：{today}",
        "",
        "| 日期 | 来源 | 主题 | 资产 | 层级 | 作者 | 验证/跟踪变量 | 素材卡 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for card in sorted(cards, key=lambda item: (item.card_date, item.source, item.topic)):
        tracking = "；".join(card.tracking_variables)
        lines.append(
            "| "
            + " | ".join(
                [
                    card.card_date,
                    card.source,
                    card.topic,
                    card.asset,
                    card.layer,
                    card.author,
                    tracking,
                    f"[{Path(card.relative_path).name}]({card.relative_path})",
                ]
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "## 使用规则",
            "",
            "- 索引只登记已经生成素材卡的内容。",
            "- 周度清算只能引用本索引中的素材卡，不直接引用原始 PDF、DOCX、转录稿或项目中间文件。",
            "- 强结论必须能反查到素材卡中的证据摘录。",
        ]
    )
    return "\n".join(lines) + "\n"


def _group_by_topic(cards: Iterable[MaterialCard]) -> dict[str, list[MaterialCard]]:
    grouped: dict[str, list[MaterialCard]] = {}
    for card in cards:
        grouped.setdefault(card.topic, []).append(card)
    return dict(sorted(grouped.items()))


def build_weekly_clearing(cards: Iterable[MaterialCard], start_date: str, end_date: str) -> str:
    card_list = sorted(cards, key=lambda item: (item.topic, item.card_date, item.source))
    grouped = _group_by_topic(card_list)
    lines = [
        f"# {start_date}_{end_date} 观点清算",
        "",
        "## 本周素材范围",
        "",
        f"- 起止日期：{start_date} 至 {end_date}",
        f"- 素材卡数量：{len(card_list)}",
        "- 数据边界：只读取本周已生成的素材卡，不读取未入卡 Excel、成交文件或原始材料。",
        "",
        "## 本周宏观锚是否变化",
        "",
        "- 待人工判断：请结合内部月报和宏观框架素材卡，手写本周宏观锚是否变化。",
        "",
        "## 按主题归并",
        "",
    ]
    for topic, topic_cards in grouped.items():
        lines.extend([f"### {topic}", ""])
        layers = " / ".join(sorted({card.layer for card in topic_cards}))
        assets = " / ".join(sorted({card.asset for card in topic_cards}))
        lines.append(f"- 覆盖层级：{layers}")
        lines.append(f"- 相关资产：{assets}")
        lines.append("- 素材卡：")
        for card in topic_cards:
            lines.append(f"  - `{card.relative_path}`")
        lines.append("- 可证伪观点：")
        for card in topic_cards:
            for view in card.falsifiable_views:
                lines.append(f"  - {card.source}/{card.author}：{view}")
        lines.append("- 跟踪变量：")
        for card in topic_cards:
            if card.tracking_variables:
                lines.append(f"  - {card.source}：{'；'.join(card.tracking_variables)}")
        lines.append("")

    lines.extend(
        [
            "## 三类结论",
            "",
            "### 三层咬合",
            "",
            "- 待人工判断：同一主题下同时出现宏观锚、中观映射、资金行为时，再写入强信号。",
            "",
            "### 链条断裂",
            "",
            "- 待人工判断：当宏观说法与资金行为或跟踪变量背离时写入预警。",
            "",
            "### 同层复读",
            "",
            "- 待人工判断：多个来源只是在同一层重复同一观点时，不作为独立印证。",
            "",
            "## 被验证 / 被证伪观点",
            "",
            "- 待人工复盘。",
            "",
            "## 下周验证窗口",
            "",
        ]
    )
    for card in card_list:
        if card.tracking_variables:
            lines.append(f"- {card.topic}：{'；'.join(card.tracking_variables)}（来源：`{card.relative_path}`）")
    lines.extend(
        [
            "",
            "## 我的投资结论（手写）",
            "",
            "- ",
        ]
    )
    return "\n".join(lines) + "\n"


def _filter_week(cards: Iterable[MaterialCard], start_date: str, end_date: str) -> list[MaterialCard]:
    return [card for card in cards if start_date <= card.card_date <= end_date]


def main() -> int:
    parser = argparse.ArgumentParser(description="Build investment material index and weekly clearing files.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--start-date")
    parser.add_argument("--end-date")
    args = parser.parse_args()

    root = args.root.resolve()
    cards = discover_cards(root)
    (root / "素材索引.md").write_text(build_index(cards), encoding="utf-8")

    if args.start_date and args.end_date:
        week_cards = _filter_week(cards, args.start_date, args.end_date)
        output_dir = root / "周度清算"
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / f"{args.start_date}_{args.end_date}_观点清算.md"
        output_path.write_text(build_weekly_clearing(week_cards, args.start_date, args.end_date), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
