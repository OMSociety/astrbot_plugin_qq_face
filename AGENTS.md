# AGENTS.md

AstrBot 插件 `qq_face`（显示名「QQ 大黄脸」）：把 QQ 原生表情接入对话——入站注释为可读标签，出站把 `<face:表情名>` 转成 OneBot `Face`，目录按协议端实例动态获取。本文件只写工具管不住、但可判定的约定。

## 命令

```bash
pip install pytest pytest-asyncio ruff
ruff format --check .
ruff check .
python -m pytest
```

- 用例按包名导入本插件（`from astrbot_plugin_qq_face.catalog import ...`），`PYTHONPATH` 要同时含仓库的父目录与宿主源码根，缺父目录会整批报 `ModuleNotFoundError`：

```powershell
$env:PYTHONPATH = "<repo parent dir>;<host core dir>"
python -m pytest
```

- 测试还要导入宿主的 `astrbot` 包（`tests/test_host_logging.py` 断言宿主 logger 契约），在没有安装宿主的解释器里会收集失败；用宿主自带虚拟环境。
- 系统临时目录不可写时给 `pytest` 加 `--basetemp=<可写目录>`。
- `requirements.txt` 为空：运行时只用宿主与本插件自身。

## 目录职责

| 路径 | 职责 |
| --- | --- |
| `main.py` | Star 装配、三个钩子、`/表情`（`/face`）命令与状态输出 |
| `platforms.py` | 平台能力判定：`PlatformResolver` 产出 `PlatformDecision` |
| `catalog.py` | `CatalogStore`：内置目录、按实例拉取、磁盘缓存与退避 |
| `models.py` | `FaceInfo` / `FaceCatalog`，别名归一化与解析 |
| `markup.py` | 代码感知的 `<face:…>` 标记解析 |
| `outbound.py` | 标记转 `Face`、按动态贴纸拆条、发送包装 |
| `inbound.py` | 入站 `message_str` 注释（表情名、@、媒体占位） |
| `prompts.py` | 临时表情语法提示词 |
| `assets/default_catalog.json` | 内置表情目录，作为无网络时的兜底 |
| `.astrbot-plugin/i18n/{zh-CN,en-US}.json` | 面板文案两语 |

## 硬约束

1. **只有验证过的 QQ 协议端才启用。** OneBot 是传输层，不代表对端是 QQ。判定顺序：`platform_overrides` 显式 `disabled` → 适配器不是 `aiocqhttp` 即禁用 → `get_version_info` 的 `app_name` 命中 `flandora`/`wechat`/`weixin` 一票否决 → 显式 `enabled` → 命中 `snowluma`/`napcat`/`llonebot`/`lagrange`/`go-cqhttp` → 最后用 `fetch_sys_faces` 是否返回数字 `q_sid` 作能力证据（`platforms.py:63-158`）。别把"尽力而为"的转换加到非 QQ 桥接上：发出去要么丢字要么报错。
2. **实例覆盖不能绕过边界。** `platform_overrides` 的 `enabled` 只在本条规则 1 的一票否决之后生效；理由是微信等桥接上没有 `Face` 组件。
3. **判定结果缓存有差别。** 启用的判定长期复用，禁用的判定 300 秒后重试；按 `platform_id` 加锁，避免并发重复探测（`platforms.py:74-92`）。
4. **一次事件只判定一次。** 结果写进 `event.set_extra("qq_face:decision")`（`main.py:27`、`main.py:151-157`），三个钩子和命令都复用它，钩子内不得重新探测。
5. **目录按实例隔离。** 磁盘缓存文件名是 `platform_id` 的 SHA-256 摘要（`catalog.py:60-63`），目录取自 `StarTools.get_data_dir("qq_face")`；写盘必须原子（临时文件加替换），缓存有效期 24 小时、刷新失败退避 3600 秒（`catalog.py:39-40`）。
6. **钩子各管一段，别串位。** `prepare_qq_event`（priority=1000）装发送包装、注释入站、触发目录刷新；`on_llm_request` 只追加临时提示词；`on_decorating_result` 以 `split=False` 在 TTS 前完成转换。真正的拆条只发生在发送路径。
7. **发送包装必须幂等。** 用 `_qq_native_face_send_wrapped` 标记防止重复包装（`outbound.py:105-116`）；重复包装会把一条消息拆成多段重复发送。
8. **未知标记原样保留。** 解析失败时把原始文本写回链（`outbound.py:43-45`），`Face(id=None)` 注释为「［QQ表情：未知］」；静默删字会让回复缺句。
9. **代码里不转换。** ```` ``` ```` 围栏、`~~~` 围栏与行内代码中的 `<face:…>` 一律当字面文本（`markup.py:26-28`）；模型在讲解语法时写出的标记不能被发成表情。
10. **入站只改 `message_str`。** 不改 `event.message_obj.message` 链；链中没有 `Face` 时直接返回，不做无谓重写（`inbound.py:29-40`）。`At` 片段沿用宿主 aiocqhttp 适配器的 ` @昵称(qq) ` 形状，保证模型只见到一种 @ 写法。
11. **提示词必须临时。** 用 `TextPart(text=...).mark_as_temp()`（`main.py:95-97`）；写进常驻系统提示词会污染历史并破坏前缀缓存。
12. **动态贴纸才拆条。** `split=True` 仅用于真实发送，动画表情（`animation_type > 0`）之后 flush 成新链（`outbound.py:75-83`）；不拆会导致动态贴纸卡住后续文本。
13. **日志只走 `from astrbot.api import logger`。** 插件源码不得 `import logging` 或 `logging.getLogger(__name__)` 兜底，否则上架审核驳回。
14. **配置项三处同步。** 改配置键要同时改 `_conf_schema.json`、`.astrbot-plugin/i18n/{zh-CN,en-US}.json` 与 README 两份配置表；`face_aliases`、`platform_overrides` 是 WebUI 自由文本里的 JSON 对象，解析失败只告警并退回空表（`main.py:195-210`），不得抛异常打断事件。
15. **版本与文档。** `metadata.yaml` 的 `version`、`__init__.py` 的 `__version__` 与 `CHANGELOG.md` 最新条目同号；README 版本徽章是 shields 动态徽章，不手改。

## 禁止

- 不引入第三方运行时依赖；`requirements.txt` 保持为空。
- 不提交 `data/`、`__pycache__`、`.pytest_cache`、`.ruff_cache`。
- 不在代码里重复写配置默认值：默认值的唯一来源是 `_conf_schema.json`。
- 不自动改 `metadata.yaml` 版本号、不打 tag、不发 Release：发版需明确指令。
