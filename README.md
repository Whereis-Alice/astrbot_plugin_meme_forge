<p align="center">
  <img src="assets/logo.svg" alt="Meme 工坊 · MEME FORGE" width="360">
</p>

# Meme 工坊

给 AstrBot 使用的本地表情包工具。发一句指令，就能用文字、图片或头像生成表情包；还支持随机表情、个人收藏、提取聊天表情、自制模板和 PJSK 手写体贴纸。

## 安装

需要 AstrBot `>=4.16,<5`、Python 3.10 或更高版本。安装依赖需要访问 PyPI，首次下载素材和安装扩展需要联网。

在 AstrBot 插件管理中从仓库地址安装：

```text
https://github.com/Whereis-Alice/astrbot_plugin_meme_forge
```

也可以将插件放入 `data/plugins/astrbot_plugin_meme_forge` 后重载。缺少生成素材时，由 AstrBot 管理员发送 `/meme工坊资源检查`。

## 开始使用

群聊中先按 AstrBot 的设置唤醒机器人，再发送指令：

```text
/meme工坊帮助                 查看可以制作的表情
/meme 喜报 "今天放假"          用文字制作表情
/meme 摸 @某人                用头像制作表情
/meme工坊随机                 随机来一张
/meme工坊搜索 喜报             搜索表情模板
/meme收藏                     引用机器人发出的表情后收藏
```

不知道某张表情需要什么图片或文字，可以发送 `/meme工坊详情 关键词` 查看。

## 图形界面

在 AstrBot Dashboard 的插件页面打开 **Meme 工坊**。可以搜索和预览表情、管理启停、查看生成记录，也可以在 **工作台** 制作模板，在 **PJSK** 页选图配文字。

## 详细文档

- [日常使用与完整指令](docs/usage.md)
- [PJSK 表情工坊](docs/pjsk.md)
- [自制表情模板](docs/maker.md)
- [安装扩展与检查素材](docs/extensions.md)
- [配置说明](docs/configuration.md)
- [常见问题](docs/troubleshooting.md)
- [更新日志](changelog.md)

## 许可证

代码使用 [AGPL-3.0-or-later](LICENSE)。第三方素材和扩展遵循各自的使用条件，来源与说明见 [第三方声明](THIRD_PARTY_NOTICES.md)。
