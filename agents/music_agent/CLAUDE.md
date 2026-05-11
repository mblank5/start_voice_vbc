# agents/music-agent — 范围指南

## 职责

音乐播放 + 内容搜索。查询用户长期记忆获取偏好（"我想听点轻松的" → 查找 favorite_genre，据此过滤）。

## 延迟预算

- 播放控制（"下一首"、"暂停"）：≤ 150 ms
- 内容搜索 + 偏好解析：≤ 500 ms

## Tool 订阅（初始）

参见 `tools_menu.py`。候选：`player_play`、`player_pause`、`player_next`、`search_tracks`、`search_albums`、`playlist_create`。

## 禁止行为

- 硬编码口味假设。推断前必须查询 memory-agent 的 LongTermMemory。
- 未确认来源合法性就播放内容（tool 层强制执行）。
