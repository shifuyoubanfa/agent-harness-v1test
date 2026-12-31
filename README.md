# agent-harness-v1test

一个无状态的 Python 3.12 示例。每次调用 `agent.invoke(message)` 只向运行平台的 `llm.chat` 传入当前消息一次，直接返回回答文本。空输入会被拒绝，调用异常原样抛出。没有记忆、历史拼接、压缩或自动重试。

## 两种交付方式

| 来源 | 部署配置 |
| --- | --- |
| Git | `https://github.com/shifuyoubanfa/agent-harness-v1test.git`，构建目录为仓库根目录，使用 `Dockerfile` |
| 容器镜像 | `ghcr.io/shifuyoubanfa/agent-harness-v1test:v1`，支持 Linux AMD64 和 ARM64 |

部署时二选一。需要复现某次发布时，固定 Git 提交号，或按对应的 `sha-<完整提交号>` 标签取得镜像摘要，再用摘要部署。

## 运行约定

原始镜像在 `/app/agent.py` 提供函数，使用非 root 用户，不含 HTTP 服务、平台 SDK 或模型密钥。平台在二次构建时加入 Runner 和 SDK，将 `/app` 与 SDK 目录加入 Python 模块搜索路径，并将启动入口设为 Runner。

```text
Runner → agent.invoke(message) → agentbox.llm.chat(message) → 受控代理 → 模型
```

Runner 传入非空字符串。SDK 提供 `from agentbox import llm` 和 `llm.chat(message: str) -> str`。由沙箱外的代理管理模型访问凭据。

## 本地检查

```sh
python3 -B -m unittest discover -s tests -v
docker build -t agent-harness-v1test:local .
docker run --rm --network none agent-harness-v1test:local python -c 'from agent import invoke; assert callable(invoke)'
```

单元测试使用模拟 SDK，不调用付费服务。仓库的发布工作流会在主分支构建文件发生变化时运行。每次发布生成一个按提交号命名的标签，并更新 `v1`。
