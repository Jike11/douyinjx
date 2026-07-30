# Douyin Link Downloader API

一个基于 FastAPI 的轻量抖音链接解析服务，可解析视频信息、下载视频，并可选调用 SiliconFlow 语音转写接口生成文本。

> [!WARNING]
> 本项目仅用于学习、研究和处理你有权访问的内容。请遵守当地法律法规、抖音服务条款及内容版权要求。抖音接口或风控策略变化可能随时导致功能失效。

## 功能

- 解析抖音分享短链和视频长链
- 返回视频描述、作者、分辨率和可播放地址
- 下载视频到本地，或直接返回文件流
- 使用 `ffmpeg` 提取音频并调用 SiliconFlow 完成语音转写
- 支持可选 Cookie、HTTP/SOCKS 代理、超时及重试配置
- 提供 Docker Compose 部署、健康检查和 GitHub Actions 测试

## 运行要求

- Python 3.10+
- `ffmpeg`：仅 `/transcribe` 接口需要
- SiliconFlow API Key：仅 `/transcribe` 接口需要

## 快速开始

```bash
git clone https://github.com/Jike11/douyinjx.git
cd douyinjx

python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'

cp .env.example .env
uvicorn main:app --host 0.0.0.0 --port 8000
```

服务启动后可访问：

- OpenAPI 文档：<http://127.0.0.1:8000/docs>
- 健康检查：<http://127.0.0.1:8000/health>

Windows PowerShell 激活虚拟环境：

```powershell
.venv\Scripts\Activate.ps1
```

## Docker 部署

```bash
cp .env.example .env
docker compose up -d --build
docker compose logs -f app
```

停止服务：

```bash
docker compose down
```

下载文件保存在宿主机的 `downloads/` 目录中，该目录下的实际内容不会被 Git 跟踪。

## 配置

应用启动时自动读取项目根目录的 `.env`。请从 `.env.example` 创建本地配置，切勿提交真实密钥。

| 变量 | 默认值 | 说明 |
|---|---|---|
| `LLM_KEY` | 空 | SiliconFlow API Key，优先使用 |
| `SILICONFLOW_API_KEY` | 空 | `LLM_KEY` 为空时的备用 Key |
| `SILICONFLOW_BASE_URL` | `https://api.siliconflow.cn` | 转写 API 地址 |
| `SILICONFLOW_TRANSCRIBE_MODEL` | `FunAudioLLM/SenseVoiceSmall` | 转写模型 |
| `DOUYIN_TIMEOUT` | `10` | HTTP 请求超时，单位为秒 |
| `DOUYIN_MAX_RETRIES` | `3` | 抖音详情接口最大重试次数 |
| `DOUYIN_CHUNK_SIZE` | `8192` | 下载写入块大小 |
| `DOUYIN_DOWNLOAD_DIR` | `downloads` | 下载目录 |
| `DOUYIN_USER_AGENT` | 内置浏览器 UA | 自定义请求 User-Agent |
| `VERIFY_SSL` | `true` | 是否校验 TLS 证书；生产环境应保持开启 |

## API 示例

### 解析视频

```bash
curl -X POST http://127.0.0.1:8000/resolve \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://v.douyin.com/xxxxxx/"}'
```

响应中的 `data` 包含 `aweme_id`、`desc`、`author`、`duration_ms`、`width`、`height`、`video_url`、`file_name` 和 `resolved_url`。

### 下载视频

保存到服务端 `downloads/`：

```bash
curl -X POST http://127.0.0.1:8000/download \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://v.douyin.com/xxxxxx/","output":"path","overwrite":false}'
```

直接返回视频流：

```bash
curl -X POST http://127.0.0.1:8000/download \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://v.douyin.com/xxxxxx/","output":"stream"}' \
  --output video.mp4
```

### 视频转写

先在 `.env` 中配置 `LLM_KEY`：

```bash
curl -X POST http://127.0.0.1:8000/transcribe \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://v.douyin.com/xxxxxx/","overwrite":false}'
```

请求体均可额外提供：

- `cookie`：可选的抖音 Cookie
- `proxy`：可选的 HTTP 或 SOCKS 代理地址

不要在日志、Issue 或截图中公开 Cookie、代理凭据和 API Key。

## 测试

```bash
pytest
```

当前测试覆盖链接解析、视频清晰度选择、转写配置和 TLS 配置。

## 安全与部署边界

服务本身不包含登录鉴权、访问限流和配额控制。若需要部署到公网，请在反向代理或 API 网关中补充身份认证、限流、请求体大小限制和日志脱敏。详细说明见 [SECURITY.md](SECURITY.md)。

## 参与贡献

请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。提交代码时不得包含 Cookie、API Key、下载内容或其他个人数据。

## 许可证

项目使用 [MIT License](LICENSE)。
