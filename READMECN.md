# Industrial Safety Assistant System 操作手册

## 1. 项目说明

这个项目是一个安全知识问答 Demo，当前已经串起了：

- 文档预处理
- Markdown 分块
- 向量化
- Milvus 存储
- BM25 + 向量混合检索
- Prompt 组装
- Flask 接口
- CLI 分步控制

## 2. 当前环境

- Python 环境：`qwen2.5`
- Anaconda：`D:\Program Files\Anaconda3`
- Git：`D:\Program Files\Git`
- Milvus：`WSL Ubuntu-24.04`
- 固定端口：`127.0.0.1:19530`

## 3. 仓库结构

```text
app.py
cli.py
config.py
README.md
READMECN.md
demo_data/
src/
```

## 4. 启动 Milvus

推荐使用 CLI：

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py milvus-up
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py milvus-status
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py milvus-down
```

如果你改过 `.wslconfig`，先执行一次：

```powershell
wsl --shutdown
```

## 5. 启动服务

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" app.py
```

默认地址：

```text
http://127.0.0.1:5000
```

## 6. CLI 使用

### 查看状态

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py status
```

### 导入样例

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py ingest-sample
```

### 导入文本

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py ingest-text --title "动火规程" --content "动火前必须审批，并完成气体检测。"
```

### 检索

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py search --query "受限空间作业前需要检测什么"
```

### 问答

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py ask --query "动火作业前需要做哪些准备"
```

### 重置知识库

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py reset-kb
```

## 7. 当前编排

1. Query 进入 `QueryRouter`
2. 高频问题直接返回缓存答案
3. 通识问题预留 WebSearch 扩展
4. 服务类问题进入知识库检索
5. 检索阶段执行向量召回 + BM25 召回
6. 结果融合后进入 `AnswerGenerator`
7. 当前生成器是 Mock 版本，后续可替换成 Qwen2.5

## 8. 代码里当前存储的数据

Milvus 使用的字段：

- `chunk_id`
- `document_title`
- `text`
- `vector`

存储格式：

- `chunk_id`：主键字符串
- `document_title`：字符串
- `text`：字符串
- `vector`：256 维浮点向量

## 9. 备注

- 当前仓库已经忽略 `__pycache__` 和 `*.pyc`
- 如果你要接远程仓库，我还需要你的远程 URL
