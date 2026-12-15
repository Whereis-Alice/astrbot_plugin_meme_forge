# 扩展与素材

[返回首页](../README.md) · [日常使用](usage.md) · [配置说明](configuration.md)

内置表情之外，可以按需要安装 `meme_emoji` 和 Gouqi 扩展。安装后通过 `/meme工坊扩展列表` 查看已经加载的扩展表情，它们也能参与随机、收藏、禁用和 Dashboard 管理。

## 内置素材

生成表情提示缺少资源时，由 AstrBot 管理员执行：

```text
/meme工坊资源检查
```

插件会检查并补齐引擎需要的素材。检查使用独立进程，超时会结束任务；可以在配置中调整超时时间。启动时默认不执行资源检查。

## meme_emoji

由 AstrBot 管理员执行：

```text
/meme工坊扩展安装 确认
```

安装完成后需要重启 AstrBot，再用 `/meme工坊扩展状态` 查看动态库、许可证、资源目录和外部加载状态。

安装前请预留约 1.1 GB 可用空间。插件使用 [anyliew/meme-emoji](https://github.com/anyliew/meme-emoji) 提供的 Rust 扩展，按当前系统和处理器选择动态库，验证上游提供的 SHA-256，并从同一 Release 下载资源。下载只解压资源目录，不需要手动上传或重命名动态库。

[anyliew/meme_emoji](https://github.com/anyliew/meme_emoji) 的 Python 实现依赖较早的生成引擎。这里使用它指向的 Rust 实现，以适配本插件的运行环境。动态库和资源不包含在插件安装包中，使用条件见 [第三方声明](../THIRD_PARTY_NOTICES.md)。

## Gouqi

先由 AstrBot 管理员发送不带确认的安装指令，阅读素材使用提示：

```text
/meme工坊Gouqi扩展安装
```

取得相关素材授权后执行：

```text
/meme工坊Gouqi扩展安装 确认
```

Gouqi 安装后立即加载，无需重启。用 `/meme工坊Gouqi扩展状态` 查看素材校验、开关和加载数量。

| 关键词 | 图片数 | 输出 |
|---|---:|---|
| 测试 | 1 | 静态图，还需 1 段文字 |
| 伊娃烧 | 1 | 动图 |
| 挥手猫 | 1 | 动图 |
| 海涅喷射 | 1 | 动图 |
| 我捏 | 2 | 动图 |
| 线稿化、线稿、素描线稿 | 1 | 静态图或跟随输入动画 |
| 小露西菲娜捏 | 1 | 动图 |
| 露西菲娜捏 | 1 | 动图 |
| 小露西菲娜旋转、小露西旋转、小菲娜旋转 | 1 | 动图 |
| 露露卡旋转 | 1 | 动图 |

素材来自 [amalopyy123/meme-generator-gouqi](https://github.com/amalopyy123/meme-generator-gouqi)。插件只下载固定审阅提交中的 31 个图片/GIF，逐项验证路径、大小和 Git blob 哈希，使用本地渲染层生成表情。

该来源未声明开源许可证，插件仓库不附带其源码或素材。安装前需取得作者及素材权利人的许可，具体说明见 [第三方声明](../THIRD_PARTY_NOTICES.md)。关闭 `gouqi_extension_enabled` 会停用这些模板，已下载素材会保留。

## 只检查状态和更新

由 AstrBot 管理员执行：

```text
/meme工坊更新检查
```

该指令检查兼容的生成引擎版本、`meme_emoji` 安装完整性和 Release、Gouqi 素材与上游提交，以及 PJSK 素材和来源。它只读取状态，不安装依赖、下载扩展或修改配置。

需要更新 `meme_emoji` 时，可按提示执行 `/meme工坊扩展更新 确认`，完成后重启 AstrBot。Gouqi 上游的新提交会显示为“未审阅”，要等待插件适配后才能安装。PJSK 素材的安装方法见 [PJSK 文档](pjsk.md)。
