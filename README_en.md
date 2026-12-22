<p align="center"><a href="README.md">中文</a> · <strong>English</strong></p>

<div align="center">

<h1><img src="https://raw.githubusercontent.com/OMSociety/astrbot_plugin_qq_face/main/logo.png" width="192" alt="QQ Yellow Faces logo"><br>QQ Yellow Faces</h1>

**Read and send native OneBot QQ faces naturally** — dynamic catalogs · instance isolation · animated-sticker splitting

[![Version](https://img.shields.io/github/v/tag/OMSociety/astrbot_plugin_qq_face?label=version&color=4c8bf5)](https://github.com/OMSociety/astrbot_plugin_qq_face/releases)
[![AstrBot](https://img.shields.io/badge/AstrBot-%E2%89%A54.30.0-6c5ce7)](https://github.com/AstrBotDevs/AstrBot)
[![License](https://img.shields.io/badge/license-MIT--NA-2da44e)](LICENSE)
[![Stars](https://img.shields.io/github/stars/OMSociety/astrbot_plugin_qq_face)](https://github.com/OMSociety/astrbot_plugin_qq_face/stargazers)
[![Issues](https://img.shields.io/github/issues/OMSociety/astrbot_plugin_qq_face)](https://github.com/OMSociety/astrbot_plugin_qq_face/issues)

</div>

The plugin brings native QQ faces into AstrBot conversations: the model writes `<face:name>` directly in a reply and the plugin converts it into a OneBot `Face` before sending, while received faces are annotated in their original order as `[QQ表情:name]` and understood in context by the model of the current conversation.

## Supported platforms

| AstrBot platform or endpoint | Sending method | Catalog policy |
| --- | --- | --- |
| SnowLuma / aiocqhttp | Native OneBot `Face` | Dynamic catalog, cache, and animated-sticker splitting |
| NapCat, LL OneBot, Lagrange, go-cqhttp / aiocqhttp | Native OneBot `Face` | Bundled catalog with automatic updates when supported |
| Other OneBot QQ forks | Native OneBot `Face` | Enabled after `fetch_sys_faces` capability verification, or by instance override |
| Other AstrBot platforms | Skipped | Prompts and messages stay intact |

## Installation

AstrBot 4.30.0 or later is required. Runtime uses AstrBot and the Python standard library.

Search for **QQ Yellow Faces** in the AstrBot WebUI plugin market, then install and enable it.

## Usage

The primary command is `/表情`, with `/face` as its English alias.

### Send manually

```text
/表情 微笑
/表情 send 捂脸
/表情 264
```

### Inspect the catalog and status

```text
/表情 list
/表情 list 菜
/表情 status
```

### Natural conversation

The plugin adds a short syntax hint to the temporary request content while the persona and chat history stay intact. The model can write a marker when it fits the conversation:

```text
That sounds good <face:点赞>
```

The conversation receives text and a native `Face` component.

## Configuration

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `enable_inbound` | Boolean | `true` | Understand received OneBot QQ faces while preserving their positions |
| `platform_overrides` | JSON object text | Empty object | Per-instance `auto`, `enabled`, or `disabled` override |
| `face_aliases` | JSON object text | Empty object | Custom alias-to-canonical-name or numeric-ID mapping |
| `prompt_face_names` | String list | Built-in recommendation list | Face names or aliases recommended to the model |

Both JSON settings are entered as text in the WebUI, for example:

```json
{
  "qq-main": "enabled"
}
```

```json
{
  "smirk": "斜眼笑"
}
```

## Data and privacy

Dynamic-catalog caches are stored in AstrBot's `data/plugin_data/qq_face/catalogs/`. Their content is limited to public face metadata, and filenames are SHA-256 digests of platform instance IDs.

Face understanding uses the model already configured for the conversation. Dynamic-catalog refreshes only call `fetch_sys_faces` on the current OneBot endpoint.

## License and acknowledgments

[OMSociety](https://github.com/OMSociety) maintains this project under the [MIT-NA](LICENSE) license. Third-party materials remain under their respective licenses. See [Sources and acknowledgments](NOTICE.md).
