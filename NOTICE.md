# 第三方代码声明 / Third-party Notices

本项目 `scripts/collector/vendor/` 目录内联了第三方代码，用于实现小红书 / 牛客采集的底层能力。这些代码的著作权归原作者所有，本仓库仅做内联打包与适配，不改变其原始授权。

## 内联代码来源

| 路径 | 上游来源 | 声明许可证 | 备注 |
|---|---|---|---|
| `scripts/collector/vendor/xhs/*.py` | [xpzouying/xiaohongshu-skills](https://github.com/xpzouying/xiaohongshu-skills) `scripts/xhs/` | MIT（据本项目 `collector-full-guide.md` 记载） | CDP 浏览器封装、登录、Cookie、搜索、详情页 |
| `scripts/collector/vendor/chrome_launcher.py` | [xpzouying/xiaohongshu-skills](https://github.com/xpzouying/xiaohongshu-skills) `scripts/chrome_launcher.py` | MIT（同上） | Chrome/Chromium 启动与端口管理 |
| `scripts/collector/vendor/nowcoder_api.py` | `nowcoder-interview-crawler/scripts/nowcoder_api.py`（作者与仓库信息未在本项目中完整记录） | 未明确记载 | 牛客搜索接口封装 |

来源依据：见 `scripts/collector/deps.py` 的 "vendor 内容来源" 注释、`scripts/collector/sources/xhs.py` 文件头、`references/collector-full-guide.md` 第 48 行。

## 重要说明

- 上游仓库 `https://github.com/xpzouying/xiaohongshu-skills` 在整理时（2026-12）访问返回 **404**（可能已删除或转为私有），因此其 LICENSE 原文无法核实。本仓库依据项目内留存的 `license: MIT` 记载进行标注。
- 若你是上述任一上游代码的著作权人，且不同意本仓库的内联使用方式，请通过 GitHub Issue 联系，我会立即移除或按你的要求处理。
- 本项目自身的原创部分（编排脚本、配置系统、文档、模板）采用 MIT 许可证，见 `LICENSE`。

## 合规使用提醒

本项目仅供个人学习与求职面试资料整理使用。采集平台数据时请：
- 遵守目标网站的 robots.txt 与服务条款；
- 控制请求频率，不进行大规模爬取；
- 不采集、不传播个人隐私信息；
- 商业使用请自行评估并获取必要的上游授权。
