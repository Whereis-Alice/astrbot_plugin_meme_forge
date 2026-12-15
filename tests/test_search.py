from __future__ import annotations

import unittest
from types import SimpleNamespace

from astrbot_plugin_meme_forge.core.engine import MemeEngine
from astrbot_plugin_meme_forge.main import MemeForgePlugin


def make_meme(key: str, keywords: list[str], tags: list[str] | None = None):
    return SimpleNamespace(
        key=key,
        info=SimpleNamespace(keywords=keywords, tags=tags or []),
    )


def make_engine(memes: list[object], config: dict | None = None) -> MemeEngine:
    engine = MemeEngine(config if config is not None else {})
    engine.memes = memes
    engine._by_key = {meme.key: meme for meme in memes}
    return engine


class MemeSearchTests(unittest.TestCase):
    def test_searches_keys_keywords_tags_and_live_aliases_case_insensitively(self) -> None:
        tea = make_meme("Bubble_Tea", ["奶茶"], ["Drink"])
        config = {"interaction": {"keyword_aliases": [{"alias": "喝一杯", "original": "奶茶"}]}}
        engine = make_engine([tea], config)

        for query in (" BUBBLE_TEA ", "奶茶", "dRINK", "喝一杯"):
            with self.subTest(query=query):
                self.assertEqual(engine.search_memes(query), [tea])

        config["interaction"]["keyword_aliases"] = [{"alias": "Tea Time", "original": "Bubble_Tea"}]
        self.assertEqual(engine.search_memes("tea TIME"), [tea])
        self.assertEqual(engine.search_memes("喝一杯"), [])

    def test_exact_matches_precede_partial_matches_and_results_are_unique(self) -> None:
        partial = make_meme("a_cat_photo", ["猫咪"], ["cat pictures"])
        exact_keyword = make_meme("z_dog", ["CAT"], ["Cat"])
        exact_alias = make_meme("y_bird", ["小鸟"])
        config = {"keyword_aliases": [{"alias": "cat", "original": "y_bird"}]}
        engine = make_engine([partial, exact_keyword, exact_alias], config)

        self.assertEqual(
            [meme.key for meme in engine.search_memes("cat")],
            ["y_bird", "z_dog", "a_cat_photo"],
        )

    def test_search_includes_disabled_and_loaded_extension_templates(self) -> None:
        extension = SimpleNamespace(key="custom", keywords=["自制小猫"], tags=["CAT"])
        disabled = make_meme("blocked", ["小猫"])
        engine = make_engine([extension, disabled], {"disabled_memes": ["blocked"]})

        self.assertEqual([meme.key for meme in engine.search_memes("猫")], ["blocked", "custom"])
        self.assertTrue(engine.is_disabled(disabled))
        self.assertFalse(engine.is_disabled(extension))

    def test_invalid_aliases_and_unknown_or_empty_queries_do_not_match(self) -> None:
        tea = make_meme("tea", ["奶茶"])
        engine = make_engine([tea], {"keyword_aliases": [{"alias": "ghost", "original": "missing"}]})

        for query in ("ghost", "PJSK", "unknown", "", " \t"):
            with self.subTest(query=query):
                self.assertEqual(engine.search_memes(query), [])


class SearchCommandTests(unittest.IsolatedAsyncioTestCase):
    @staticmethod
    async def collect(engine: MemeEngine, message: str) -> str:
        plugin = MemeForgePlugin.__new__(MemeForgePlugin)
        plugin.engine = engine
        event = SimpleNamespace(message_str=message, plain_result=lambda text: text)
        return "\n".join([result async for result in plugin.search_memes(event)])

    async def test_missing_query_and_no_results_have_clear_responses(self) -> None:
        engine = make_engine([])
        self.assertIn("用法：/meme工坊搜索 <关键词>", await self.collect(engine, "/meme工坊搜索"))
        self.assertIn("没有找到与「奶茶」相关的表情", await self.collect(engine, "/meme搜索 奶茶"))

    async def test_command_reports_total_limits_rows_and_marks_disabled_state(self) -> None:
        memes = [make_meme(f"cat_{number:02}", [f"猫咪{number:02}"]) for number in range(18)]
        engine = make_engine(memes, {"disabled_memes": ["cat_00"]})

        output = await self.collect(engine, "/meme搜索 猫咪")

        self.assertIn("找到 18 个相关表情", output)
        self.assertIn("1. 猫咪00（key: cat_00，已禁用）", output)
        self.assertIn("2. 猫咪01（key: cat_01，可用）", output)
        self.assertIn("15. 猫咪14", output)
        self.assertNotIn("cat_15", output)
        self.assertIn("仅显示前 15 条", output)
        self.assertIn("/meme工坊详情 <触发词或 key>", output)

    async def test_multiword_alias_and_key_only_templates_are_usable(self) -> None:
        meme = make_meme("key_only", [])
        engine = make_engine([meme], {"keyword_aliases": [{"alias": "tea time", "original": "key_only"}]})

        output = await self.collect(engine, "/meme工坊搜索 tea time")

        self.assertIn("找到 1 个相关表情", output)
        self.assertIn("1. key_only（key: key_only，可用）", output)
        self.assertNotIn("仅显示前", output)


if __name__ == "__main__":
    unittest.main()
