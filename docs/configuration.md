# 配置说明

[返回首页](../README.md) · [日常使用](usage.md) · [常见问题](troubleshooting.md)

在 AstrBot 的插件配置页面展开对应分类进行修改。大部分情况保留默认值即可；下载慢时调整下载超时，机器负载高时降低并行生成数。

配置已按用途重新分组。第一次重载后，AstrBot 会按新结构重新生成配置；之前手动修改过的值需要重新设置。

下表中的名称是配置文件里的字段名，方便查找。页面将它们按用途分组；标注“重载后生效”的项目，在保存后还需重载插件。

## 触发与关键词（interaction）

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `require_wake` | `true` | 群聊遵循 AstrBot 的唤醒规则，私聊遵循 AstrBot 的私聊唤醒设置 |
| `trigger_prefix` | `meme` | 生成前缀；设为空即可直接使用 `/关键词` |
| `fuzzy_match` | `false` | 在整条消息中查找关键词，开启后可能误触发 |
| `keyword_aliases` | `[]` | 将自定义触发词映射到现有表情的 key 或关键词 |

## 图片生成（generation）

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `generation_timeout` | `30` | 单次等待时限，单位秒；超时后后台计算仍占用并行名额，结束后释放 |
| `max_parallel_generations` | `2` | 同时运行的生成任务数；重载后生效 |
| `compress_output` | `true` | 缩小过大的静态输出图，动画保持原样 |
| `max_output_size` | `512` | 静态输出图最大边长，单位像素 |
| `transparent_output_as_gif` | `true` | 含透明区域的成图改用 GIF 发送，改善部分 QQ 客户端的透明显示 |
| `max_input_image_mb` | `20` | 单张输入图片大小上限，单位 MB |
| `avatar_cache_size` | `20` | 内存中缓存的头像数，设为 `0` 关闭；重载后清空 |
| `allow_private_image_urls` | `false` | 允许从本机或内网 HTTP 地址取图；仅供可信适配器的内网媒体服务，重载后生效 |

配置了网络代理时，代理本身对上游地址的解析和访问策略属于管理员的信任边界。

## 收藏与记录（collections）

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `max_favorites` | `50` | 每位用户的收藏上限，超出后移除最早条目 |
| `history_limit` | `500` | 保存的成功生成记录总数，范围 100–2000 |
| `disabled_memes` | `[]` | 禁用表情的 key 列表，推荐用禁用/启用指令或 Dashboard 管理 |

个人运行期最近 3 项记录与这里的持久化记录分开，重载插件后清空。

## 表情提取（grabber）

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `grabber_enabled` | `true` | 启用提取功能 |
| `grabber_send_mode` | `file` | 静态图默认发送方式：`file` 文件、`image` 图片；单次指令可以覆盖 |
| `grabber_max_files` | `8` | 单次最多提取数量，范围 1–20 |
| `grabber_retention_minutes` | `60` | 临时文件保留分钟数，范围 5–10080 |
| `grabber_list_mode` | `disabled` | 群聊范围：`disabled` 不限制、`whitelist` 白名单、`blacklist` 黑名单 |
| `grabber_group_list` | 空 | 群号列表，每行一个；私聊不受群列表限制 |

## 自制模板（maker）

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `maker_enabled` | `true` | 加载自制模板并启用工作台；关闭后模板文件保留 |

## PJSK 表情（pjsk）

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `pjsk_enabled` | `true` | 启用 `/sk` 系列指令和 Dashboard 的 PJSK 功能 |
| `pjsk_download_timeout` | `1800` | 素材下载超时，单位秒；范围 120–3600，重载后生效 |
| `pjsk_output_scale` | `2` | 默认输出倍数，范围 1–4；单次可用 `--scale` 覆盖 |

底图尺寸为 296×256，输出倍数越大，文件也越大。关闭 PJSK 后，已下载素材保留。

## 资源与扩展（resources）

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `check_resources_on_start` | `false` | 启动后在后台检查内置资源，也可手动执行资源检查指令 |
| `resource_check_timeout` | `180` | 内置资源检查超时，单位秒 |
| `extension_download_timeout` | `1800` | `meme_emoji` 扩展下载超时，单位秒；重载后生效 |
| `gouqi_extension_enabled` | `true` | 加载已安装的 Gouqi 模板；重载后生效，关闭后素材保留 |
| `gouqi_download_timeout` | `600` | Gouqi 素材下载超时，单位秒；重载后生效 |

## Dashboard（dashboard）

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `dashboard_preview_max_mb` | `4` | 单张预览或素材传到浏览器的大小上限，单位 MB；超出后不显示预览 |
