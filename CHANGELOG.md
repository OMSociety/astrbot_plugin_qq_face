# Changelog

本项目的更改记录在此文件。

All notable changes to this project are documented in this file.

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)；
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.2] - 2026-12-02

### 变更

- 框架基线抬到 AstrBot 4.30.0：`metadata.yaml` 声明 `astrbot_version: ">=4.30.0"`，Ruff 目标版本改为 `py312`。

### 修复

- 入站消息重建按组件顺序保留图片、语音、视频、文件和引用，分别标记为 `[图片]`、`[语音]`、`[视频]`、`[文件]`、`[引用]`。
- 入站 @ 段改按宿主 ` @昵称(QQ号) ` 格式书写，与宿主 `message_str` 的既有约定一致。

### Changed

- Raise the framework baseline to AstrBot 4.30.0: declare `astrbot_version: ">=4.30.0"` in `metadata.yaml` and target `py312` in Ruff.

### Fixed

- Inbound message reconstruction keeps images, voice, video, files, and replies in position as `[图片]`, `[语音]`, `[视频]`, `[文件]`, and `[引用]` markers.
- Inbound @ segments follow the host ` @nickname(qq) ` format already used in `message_str`.

## [1.0.1] - 2026-11-18

### 修复

- 插件日志统一从 `astrbot.api` 导入，满足插件市场的宿主日志规范。

### Fixed

- Import the plugin logger from `astrbot.api` to follow the host logging requirements for the plugin market.
