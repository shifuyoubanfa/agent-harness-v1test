# agent-harness-v1test

一个无状态的 Python 3.12 文本智能体示例。仓库名沿用初版，当前示例发布为 **v3**。入口 `agent:invoke` 直接接收请求字典，返回回答字典。

## 一轮问答

**请求**

```json
{
  "session_id": "meeting-1",
  "turn_id": "turn-1",
  "input": {"text": "二加二是多少？"}
}
```

**响应示例**

```json
{"output": {"text": "四"}}
```

每次新提问更换 `turn_id`，同一会话保持 `session_id`。仅支持上述文本字段，所有值均为非空字符串。请省略预留的音频和视频字段。

```text
Runner → agent.invoke(request) → agentbox_sdk.llm.chat(input.text) → output.text
```

每个有效请求只调用一次 SDK。会话和轮次编号不拼入问题。无记忆、无上下文压缩、无自动重试。无效输入在模型调用前被拒绝，模型调用异常向运行平台传递。

## 两种交付方式

| 来源 | 配置 |
|---|---|
| Git | `https://github.com/shifuyoubanfa/agent-harness-v1test.git`，分支 `main`，根目录 `Dockerfile` |
| 已有镜像 | `ghcr.io/shifuyoubanfa/agent-harness-v1test:v3`，支持 Linux AMD64 和 ARM64 |

两种方式都使用 `/app/agent.py` 和入口 `agent:invoke`。原始镜像使用非 root 用户。运行平台负责加载函数并提供 `from agentbox_sdk import llm` 和 `llm.chat(message: str) -> str`。原始镜像不包含 HTTP 服务、SDK 或模型凭据，单独启动镜像不会自动提供问答接口。

## 测试与版本

在仓库根目录运行 `python3.12 -B -m unittest discover -s tests -v`。测试使用模拟 SDK，无需模型账户。

GitHub Actions 在主分支相关文件变化时运行测试，通过后发布 `v3` 和 `sha-<完整提交号>`。固定版本时请使用完整 Git 提交号或镜像摘要。旧标签保持原样。

| 镜像版本 | 企业函数输入输出 | 平台 SDK 导入名 |
|---|---|---|
| `v3`（当前） | 结构化文本 | `agentbox_sdk` |
| `v2` | 结构化文本 | `agentbox` |
| `v1` | 字符串 | `agentbox` |
