# 贡献指南

感谢你对项目的关注。提交改动前，请先搜索已有 Issue，避免重复工作。

## 本地开发

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
cp .env.example .env
pytest
```

## 提交要求

- 不要提交 Cookie、API Key、下载的视频、音频或其他个人数据。
- 新功能和缺陷修复应尽量补充测试。
- 保持改动聚焦，并在 Pull Request 中说明背景、行为变化和验证方式。
- 涉及抖音接口或签名逻辑时，请说明兼容性影响，但不要提交绕过访问控制的账号凭据。

## 报告问题

Issue 中请包含 Python 版本、运行方式、可复现步骤和已脱敏的错误日志。安全问题请遵循 [SECURITY.md](SECURITY.md)，不要公开披露。
