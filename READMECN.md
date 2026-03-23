# 安全知识问答系统基础 Demo 操作手册

## 1. 当前系统说明

这个仓库已经按你前面给出的项目架构，搭出了一套可运行的基础 Demo，当前覆盖的链路如下：

1. 文本预处理：清理换行、空白字符，保留 Markdown 段落结构。
2. 文本分块：按段落和长度切分知识片段。
3. 向量化：默认使用本地轻量 Embedding，可切换到 `sentence-transformers`。
4. 向量存储：优先连接本机 Milvus，Milvus 不可用时自动回退到内存。
5. 检索：向量检索 + BM25 混合召回，并做简单重排。
6. 路由：支持高频问题、通识问题、服务类问题三类路由。
7. 生成：当前为 Mock 生成模块，已预留后续接入 Qwen2.5 / LoRA / vLLM 的位置。
8. 服务接口：提供 Flask API。
9. CLI：支持把每个步骤拆开单独执行。

## 2. 当前环境状态

### 2.1 已安装软件

1. Anaconda 安装目录：`D:\Program Files\Anaconda3`
2. Conda 环境名称：`qwen2.5`
3. Git 安装目录：`D:\Program Files\Git`
4. Milvus 部署位置：`WSL Ubuntu-24.04:/opt/milvus-compose`

### 2.2 Milvus 当前状态

当前使用的是分体式部署：

- `milvus-etcd`
- `milvus-minio`
- `milvus-standalone`

Milvus 对外端口为：

- `127.0.0.1:19530`

当前 Python 侧已经验证可连通。

### 2.3 已做的系统级固定化配置

为了让 Windows 侧稳定访问 WSL 中的 Milvus，已经完成以下固定化配置：

1. `%UserProfile%\\.wslconfig` 已写入 WSL 全局网络配置
2. 已切换为 `mirrored` 网络模式
3. 已关闭 WSL 的 Hyper-V 防火墙限制
4. 已启用 `dnsTunneling` 和 `autoProxy`
5. 已把 `vmIdleTimeout` 拉长，降低 WSL 空闲自动退出的概率
6. 已在 `Ubuntu-24.04` 中创建并启用 `milvus-compose.service`
7. 当前 `docker` 与 `milvus-compose.service` 都会通过 `systemd` 管理

当前固定访问端口为：

- `127.0.0.1:19530`

## 3. 仓库结构

```text
app.py
cli.py
config.py
READMECN.md
demo_data/
src/
```

主要文件说明：

1. `app.py`：Flask 接口入口。
2. `cli.py`：命令行入口，可单独控制每个步骤。
3. `config.py`：系统配置。
4. `demo_data/safety_docs.py`：内置安全生产样例数据。
5. `src/components/preprocess.py`：预处理组件。
6. `src/components/chunker.py`：文本分块组件。
7. `src/components/embeddings.py`：向量化组件。
8. `src/components/vector_store.py`：Milvus / 内存向量库封装。
9. `src/components/retriever.py`：混合检索组件。
10. `src/components/router.py`：问题路由与服务类问题分类。
11. `src/components/generator.py`：答案生成组件。
12. `src/services/demo_service.py`：业务编排核心。

## 4. 启动前准备

### 4.1 启动 Milvus

推荐直接用项目自带 CLI 控制。当前 CLI 已改成通过 `systemd` 控制 Milvus，不再依赖临时后台保活进程。

启动：

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py milvus-up
```

查看状态：

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py milvus-status
```

停止：

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py milvus-down
```

如果需要手工控制，也可以执行：

```powershell
wsl -d Ubuntu-24.04 -u root -- bash -lc "systemctl start docker && systemctl start milvus-compose.service"
```

停止：

```powershell
wsl -d Ubuntu-24.04 -u root -- bash -lc "systemctl stop milvus-compose.service"
```

如果你修改了 `%UserProfile%\\.wslconfig`，需要执行一次：

```powershell
wsl --shutdown
```

然后重新启动任意 WSL 发行版，让新配置生效。

### 4.2 激活 Conda 环境

```powershell
& "D:\Program Files\Anaconda3\Scripts\conda.exe" activate qwen2.5
```

如果当前终端里 `conda activate` 不生效，也可以直接使用：

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py status
```

### 4.3 安装依赖

```powershell
& "D:\Program Files\Anaconda3\Scripts\conda.exe" run -n qwen2.5 pip install -r requirements.txt
```

## 5. 配置说明

配置文件在 `config.py`。

常用配置如下：

1. `VECTOR_BACKEND`
   可选值：`auto`、`milvus`、`memory`
2. `MILVUS_URI`
   默认值：`http://127.0.0.1:19530`
3. `MILVUS_COLLECTION`
   默认值：`safety_qa_demo`
4. `EMBEDDING_BACKEND`
   默认值：`simple`
   可切换为：`sentence-transformers`
5. `EMBEDDING_MODEL_NAME`
   默认值：`BAAI/bge-small-zh-v1.5`
6. `CHUNK_SIZE`
   分块长度
7. `CHUNK_OVERLAP`
   分块重叠长度
8. `TOP_K`
   检索返回条数

## 6. 如何使用这个系统

### 6.1 方式一：使用 CLI

CLI 入口是 `cli.py`，适合调试每个步骤。

#### 查看系统状态

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py status
```

#### 控制 Milvus

启动：

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py milvus-up
```

查看状态：

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py milvus-status
```

停止：

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py milvus-down
```

这个命令本质上会调用：

1. `systemctl start milvus-compose.service`
2. `systemctl stop milvus-compose.service`
3. `docker compose ps`

#### 导入内置样例文档

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py ingest-sample
```

#### 导入自定义文本

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py ingest-text --title "动火规程" --content "动火前必须审批，并完成气体检测。"
```

#### 导入本地文件

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py ingest-file --file ".\demo_data\my_rule.md"
```

#### 仅做预处理

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py preprocess --file ".\demo_data\my_rule.md"
```

将预处理结果输出到文件：

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py preprocess --file ".\demo_data\my_rule.md" --output ".\demo_data\cleaned.md"
```

#### 仅做分块

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py chunk --file ".\demo_data\my_rule.md"
```

#### 仅做向量化

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py embed --file ".\demo_data\my_rule.md"
```

#### 仅做检索

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py search --query "动火作业前需要做哪些准备"
```

#### 执行完整问答

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py ask --query "受限空间作业前需要检测什么"
```

#### 清空当前知识库

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py reset-kb
```

### 6.2 方式二：使用 Flask API

启动服务：

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" app.py
```

默认地址：

```text
http://127.0.0.1:5000
```

#### 健康检查

```powershell
Invoke-RestMethod -Method Get -Uri http://127.0.0.1:5000/health
```

#### 查看系统状态

```powershell
Invoke-RestMethod -Method Get -Uri http://127.0.0.1:5000/api/status
```

#### 导入样例文档

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/ingest/sample
```

#### 导入自定义文本

```powershell
$body = @{
  title = "高处作业制度"
  content = "高处作业人员必须正确佩戴安全带，并检查作业平台。"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/ingest/text -ContentType "application/json" -Body $body
```

#### 提问

```powershell
$body = @{
  query = "动火作业前需要做哪些准备"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/ask -ContentType "application/json" -Body $body
```

#### 重置知识库

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/reset
```

## 7. 系统内部执行步骤

当你执行一次完整问答时，系统内部流程如下：

1. 用户问题进入 `QueryRouter`
2. 先判断是否属于高频问题
3. 如果不是高频问题，判断是通识类还是服务类
4. 服务类问题再细分为：
   `simple`、`hypothetical`、`sub_query`、`traceback`
5. 调用 `HybridRetriever`
6. `HybridRetriever` 同时执行：
   向量检索 + BM25 检索
7. 对结果进行简单重排
8. `AnswerGenerator` 组装 Prompt
9. 生成最终答案

## 8. 常见操作场景

### 8.1 第一次启动

建议按这个顺序：

1. 执行 `cli.py milvus-up`
2. 安装 Python 依赖
3. 执行 `cli.py status`
4. 执行 `cli.py ingest-sample`
5. 执行 `cli.py ask --query "动火作业前需要做哪些准备"`

说明：

Milvus 刚启动后的前几秒，`Proxy` 可能还没有完全 ready，`pymilvus` 连接时看到短暂重试是正常现象，等待几秒后再执行查询即可。

### 8.2 替换成自己的知识库

1. 准备 Markdown 或 UTF-8 文本文件
2. 用 `preprocess` 看清洗效果
3. 用 `chunk` 查看分块是否合理
4. 用 `ingest-file` 写入知识库
5. 用 `search` 验证召回结果
6. 用 `ask` 验证最终回答

### 8.3 重新开始一套干净知识库

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py reset-kb
```

## 9. 已实现与未实现部分

### 已实现

1. 基础预处理
2. Markdown 分块
3. Embedding
4. Milvus 向量入库与检索
5. BM25 + 向量混合检索
6. 简单重排
7. 路由与问答接口
8. Flask API
9. CLI 分步骤控制

### 当前仍是 Demo 的部分

1. 真实 PDF / DOC / PPT 清洗还未接入
2. 真实 BGE-M3、BGE-Reranker-Large 还未接入
3. 真实 Qwen2.5-7B-INT4 / LoRA / vLLM 还未接入
4. Redis 高频缓存还未接入
5. MySQL 高频问答表还未接入
6. WebSearch 只保留了扩展点

## 10. 下一步建议

如果你要继续往简历里的版本靠近，建议按这个顺序演进：

1. 把 `EMBEDDING_BACKEND` 从 `simple` 切到 `sentence-transformers`
2. 接入真实中文 Embedding 模型
3. 加入独立 Reranker
4. 接入 Qwen 推理接口
5. 再把 Redis / MySQL / WebSearch 接进来

这样可以保证每一步都能独立验证，不会一次改太多导致排障困难。
