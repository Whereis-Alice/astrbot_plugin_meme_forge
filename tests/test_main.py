from __future__ import annotations

import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from astrbot.core import AstrBotConfig

from astrbot_plugin_meme_forge.core.arguments import strip_trigger_prefix
from astrbot_plugin_meme_forge.core.config import get_config_value
from astrbot_plugin_meme_forge.main import MemeForgePlugin


class TriggerPrefixTests(unittest.TestCase):
    def test_word_prefix_requires_boundary(self) -> None:
        self.assertEqual(
            strip_trigger_prefix("meme 奶茶 左手", "meme"),
            "奶茶 左手",
        )
        self.assertIsNone(strip_trigger_prefix("meme工坊帮助", "meme"))

    def test_punctuation_prefix_can_touch_keyword(self) -> None:
        self.assertEqual(
            strip_trigger_prefix("#奶茶 左手", "#"),
            "奶茶 左手",
        )

    def test_empty_prefix_keeps_direct_keyword(self) -> None:
        self.assertEqual(
            strip_trigger_prefix("奶茶 左手", ""),
            "奶茶 左手",
        )


class PluginSchemaTests(unittest.TestCase):
    def test_keyword_aliases_use_astrbot_template_list_schema(self) -> None:
        schema_path = Path(__file__).parents[1] / "_conf_schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        alias_schema = schema["interaction"]["items"]["keyword_aliases"]
        template = alias_schema["templates"]["alias_mapping"]
        self.assertEqual(set(template["items"]), {"alias", "original"})
        self.assertTrue(schema["interaction"]["collapsed"] is False)
        self.assertTrue(all(
            schema[group]["collapsed"]
            for group in ("generation", "collections", "grabber", "maker", "pjsk", "resources", "webui")
        ))

        with tempfile.TemporaryDirectory() as directory:
            raw_config = AstrBotConfig(
                str(Path(directory) / "config.json"),
                schema=schema,
            )
        self.assertEqual(get_config_value(raw_config, "keyword_aliases", None), [])
        self.assertEqual(get_config_value(raw_config, "max_favorites", None), 50)
        self.assertTrue(get_config_value(raw_config, "grabber_enabled", None))
        self.assertEqual(get_config_value(raw_config, "grabber_send_mode", None), "file")
        self.assertEqual(get_config_value(raw_config, "grabber_max_files", None), 8)
        self.assertEqual(get_config_value(raw_config, "history_limit", None), 500)
        self.assertEqual(get_config_value(raw_config, "dashboard_preview_max_mb", None), 4)
        self.assertEqual(get_config_value(raw_config, "avatar_cache_size", None), 20)
        self.assertFalse(get_config_value(raw_config, "allow_private_image_urls", True))
        self.assertTrue(get_config_value(raw_config, "transparent_output_as_gif", None))
        self.assertIn("keyword_aliases", raw_config["interaction"])
        self.assertNotIn("keyword_aliases", raw_config)
        self.assertIn("webui", raw_config)
        self.assertNotIn("dashboard", raw_config)


class RecentMemeTests(unittest.TestCase):
    class Event:
        def __init__(self, sender_id: str, platform: str = "test") -> None:
            self.sender_id = sender_id
            self.platform = platform

        def get_sender_id(self) -> str:
            return self.sender_id

        def get_platform_name(self) -> str:
            return self.platform

    def test_keeps_three_distinct_memes_per_sender(self) -> None:
        plugin = MemeForgePlugin.__new__(MemeForgePlugin)
        plugin._recent_memes = {}
        plugin.engine = SimpleNamespace(get_keywords=lambda meme: [meme.keyword])
        event = self.Event("alice")
        memes = [SimpleNamespace(key=f"meme_{index}", keyword=f"表情{index}") for index in range(4)]

        for meme in memes:
            plugin._remember_meme(event, meme)

        history = plugin._recent_memes["test:alice"]
        self.assertEqual([entry[1] for entry in history], ["meme_3", "meme_2", "meme_1"])

        plugin._remember_meme(event, memes[1], "自定义触发词")
        self.assertEqual(
            plugin._recent_memes["test:alice"],
            [("自定义触发词", "meme_1"), ("表情3", "meme_3"), ("表情2", "meme_2")],
        )

        other_event = self.Event("bob")
        self.assertNotIn("test:bob", plugin._recent_memes)
        plugin._remember_meme(other_event, memes[0])
        self.assertEqual(plugin._recent_memes["test:bob"], [("表情0", "meme_0")])


class DisabledListTests(unittest.TestCase):
    @staticmethod
    def _plugin(disabled: list[str]) -> MemeForgePlugin:
        plugin = MemeForgePlugin.__new__(MemeForgePlugin)
        plugin.config = {"disabled_memes": list(disabled)}
        plugin.engine = SimpleNamespace(
            canonical_key=lambda value: {"旧别名": "old_meme"}.get(value, value)
        )
        return plugin

    def test_enabling_drops_stable_key_and_stale_alias(self) -> None:
        plugin = self._plugin(["petpet", "旧别名"])
        self.assertEqual(plugin._next_disabled_list(["old_meme"], True), ["petpet"])

    def test_disabling_appends_sorted_targets(self) -> None:
        plugin = self._plugin(["petpet", "旧别名"])
        self.assertEqual(
            plugin._next_disabled_list(["kiss", "hug"], False),
            ["petpet", "旧别名", "hug", "kiss"],
        )

    def test_disabling_never_duplicates_existing_entries(self) -> None:
        plugin = self._plugin(["petpet"])
        self.assertEqual(plugin._next_disabled_list(["petpet"], False), ["petpet"])

    def test_missing_config_key_falls_back_to_empty_list(self) -> None:
        plugin = self._plugin([])
        plugin.config = {}
        self.assertEqual(plugin._disabled_keys(), [])
        self.assertEqual(plugin._next_disabled_list(["kiss"], False), ["kiss"])


class UpdateDisabledListTests(unittest.IsolatedAsyncioTestCase):
    class FakeConfig(dict):
        def __init__(self, *args, **kwargs) -> None:
            super().__init__(*args, **kwargs)
            self.saves = 0

        def save_config(self) -> None:
            self.saves += 1

    @classmethod
    def _plugin(cls, disabled: list[str]) -> MemeForgePlugin:
        plugin = MemeForgePlugin.__new__(MemeForgePlugin)
        plugin.config = cls.FakeConfig({"disabled_memes": list(disabled)})
        plugin.engine = SimpleNamespace(
            canonical_key=lambda value: {"旧别名": "old_meme"}.get(value, value)
        )
        plugin._config_lock = asyncio.Lock()
        return plugin

    async def test_writes_list_and_saves_once(self) -> None:
        plugin = self._plugin(["petpet"])

        self.assertTrue(await plugin._update_disabled_list(["kiss"], False))

        self.assertEqual(plugin.config["disabled_memes"], ["petpet", "kiss"])
        self.assertEqual(plugin.config.saves, 1)

    async def test_updates_the_grouped_astrbot_config_shape(self) -> None:
        plugin = MemeForgePlugin.__new__(MemeForgePlugin)
        plugin.config = self.FakeConfig({"collections": {"disabled_memes": ["petpet"]}})
        plugin.engine = SimpleNamespace(canonical_key=lambda value: value)
        plugin._config_lock = asyncio.Lock()

        self.assertTrue(await plugin._update_disabled_list(["kiss"], False))

        self.assertEqual(
            plugin.config["collections"]["disabled_memes"], ["petpet", "kiss"]
        )
        self.assertNotIn("disabled_memes", plugin.config)

    async def test_repeated_disable_preserves_order_without_saving(self) -> None:
        plugin = self._plugin(["petpet", "kiss"])
        self.assertFalse(await plugin._update_disabled_list(["petpet"], False))
        self.assertEqual(plugin.config["disabled_memes"], ["petpet", "kiss"])
        self.assertEqual(plugin.config.saves, 0)

    async def test_concurrent_disables_keep_both_independent_changes(self) -> None:
        plugin = self._plugin([])

        await asyncio.gather(
            plugin._update_disabled_list(["a"], False),
            plugin._update_disabled_list(["b"], False),
        )

        self.assertEqual(plugin.config.saves, 2)
        self.assertEqual(set(plugin.config["disabled_memes"]), {"a", "b"})

    async def test_concurrent_enable_and_disable_keep_both_changes(self) -> None:
        plugin = self._plugin(["a", "旧别名"])

        await asyncio.gather(
            plugin._update_disabled_list(["a", "old_meme"], True),
            plugin._update_disabled_list(["b"], False),
        )

        self.assertEqual(plugin.config.saves, 2)
        self.assertEqual(plugin.config["disabled_memes"], ["b"])

    async def test_save_failure_restores_previous_in_memory_state(self) -> None:
        plugin = self._plugin(["petpet"])

        def fail_to_save() -> None:
            raise OSError("disk full")

        plugin.config.save_config = fail_to_save
        with self.assertRaisesRegex(OSError, "disk full"):
            await plugin._update_disabled_list(["kiss"], False)
        self.assertEqual(plugin.config["disabled_memes"], ["petpet"])

    async def test_chat_commands_share_atomic_update_path(self) -> None:
        plugin = self._plugin(["a"])

        async def collect(handler, message: str) -> list[str]:
            event = SimpleNamespace(message_str=message, plain_result=lambda text: text)
            return [result async for result in handler(event)]

        responses = await asyncio.gather(
            collect(plugin.enable_meme, "/meme工坊启用 a"),
            collect(plugin.disable_meme, "/meme工坊禁用 b"),
        )

        self.assertEqual(plugin.config["disabled_memes"], ["b"])
        self.assertEqual(plugin.config.saves, 2)
        self.assertEqual(responses, [["已启用 meme：a"], ["已禁用 meme：b"]])


if __name__ == "__main__":
    unittest.main()
