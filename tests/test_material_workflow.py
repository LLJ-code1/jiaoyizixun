import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from material_workflow import (  # noqa: E402
    build_index,
    build_weekly_clearing,
    parse_material_card,
    validate_material_card,
)


class MaterialWorkflowTests(unittest.TestCase):
    def test_validate_material_card_requires_core_sections(self):
        card = """# 2026-06-15 格隆汇 AI硬件 素材卡

## 元信息
- 来源：格隆汇
- 日期：2026-06-15
- 原始文件：source.md
- 作者：王炽
- 来源类型：文字观点
- 证据状态：summarized

## 层级与资产
- 层级：资金行为
- 资产：A股
- 主题：AI硬件

## 可证伪观点
- 王炽认为AI金属会获得资金承接，因为科技休整期资金需要新方向，验证窗口为未来数周。

## 传导链
- 宏观锚：流动性扰动缓和
- 中观映射：AI硬件业绩验证
- 资金行为：减煤炭、看AI金属

## 反证条件
- FOMC后风险偏好转弱，且AI硬件财报不及预期。

## 跟踪变量
- FOMC、美光财报、铜铝库存。

## 一句话可转述
宏观扰动缓和后，资金可能从高位科技切向AI金属。

## 证据摘录
王炽减持煤炭，关注钼钨锗和有色锂矿。
"""
        self.assertEqual(validate_material_card(card), [])

    def test_build_index_lists_cards_with_search_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source_dir = root / "格隆汇"
            source_dir.mkdir()
            card_path = source_dir / "2026-06-15_格隆汇_AI硬件_素材卡.md"
            card_path.write_text(
                """# 2026-06-15 格隆汇 AI硬件 素材卡

## 元信息
- 来源：格隆汇
- 日期：2026-06-15
- 原始文件：source.md
- 作者：王炽
- 来源类型：文字观点
- 证据状态：summarized

## 层级与资产
- 层级：资金行为
- 资产：A股
- 主题：AI硬件

## 可证伪观点
- 王炽认为AI金属会获得资金承接，因为科技休整期资金需要新方向，验证窗口为未来数周。

## 传导链
- 宏观锚：流动性扰动缓和
- 中观映射：AI硬件业绩验证
- 资金行为：减煤炭、看AI金属

## 反证条件
- FOMC后风险偏好转弱，且AI硬件财报不及预期。

## 跟踪变量
- FOMC、美光财报、铜铝库存。

## 一句话可转述
宏观扰动缓和后，资金可能从高位科技切向AI金属。

## 证据摘录
王炽减持煤炭，关注钼钨锗和有色锂矿。
""",
                encoding="utf-8",
            )
            cards = [parse_material_card(card_path, root)]
            index = build_index(cards)
            self.assertIn("| 2026-06-15 | 格隆汇 | AI硬件 | A股 | 资金行为 |", index)
            self.assertIn("2026-06-15_格隆汇_AI硬件_素材卡.md", index)

    def test_weekly_clearing_uses_only_card_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source_dir = root / "微信公众号宏观"
            source_dir.mkdir()
            card_path = source_dir / "2026-05-16_微信公众号宏观_输入型通胀_素材卡.md"
            card_path.write_text(
                """# 2026-05-16 微信公众号宏观 输入型通胀 素材卡

## 元信息
- 来源：微信公众号宏观
- 日期：2026-05-16
- 原始文件：source.md
- 作者：中国银河宏观
- 来源类型：公众号文章
- 证据状态：plain_content

## 层级与资产
- 层级：框架方法
- 资产：A股 / 中长债 / 商品
- 主题：输入型通胀

## 可证伪观点
- 中国银河宏观认为PPI上行、CPI温和复苏的结构性通胀更可能出现，因为供强需弱没有根本扭转，验证窗口为2026年内PPI/CPI数据。

## 传导链
- 宏观锚：输入型通胀压力攀升
- 中观映射：PPI上行但CPI温和
- 资金行为：未涉及

## 反证条件
- CPI大幅上行并触发总量紧缩。

## 跟踪变量
- CRB、PPIRM、PPI、CPI、央行宽松动作。

## 一句话可转述
输入型通胀或更像结构性通胀，对股债影响取决于成本能否传导。

## 证据摘录
供强需弱决定2026年国内通胀大概率呈现PPI上行、CPI仅温和复苏。
""",
                encoding="utf-8",
            )
            cards = [parse_material_card(card_path, root)]
            clearing = build_weekly_clearing(cards, "2026-05-11", "2026-05-17")
            self.assertIn("输入型通胀", clearing)
            self.assertIn("2026-05-16_微信公众号宏观_输入型通胀_素材卡.md", clearing)
            self.assertNotIn("宏观日报", clearing)
            self.assertNotIn("交易记录", clearing)


if __name__ == "__main__":
    unittest.main()
