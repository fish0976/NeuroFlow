# NeuroFlow 系统架构

## 目标

系统将离线 EEG 实验与在线数据流使用同一套预处理和模型语义连接起来，同时把数据来源与业务逻辑解耦，以便未来替换为真实设备。

## 组件

| 层 | 主要文件 | 职责 |
| --- | --- | --- |
| 数据源 | `real_data.py`, `eeg_sources.py` | EDF 下载/读取、数据源目录、设备包格式 |
| 信号处理 | `preprocessing.py`, `quality.py` | 滤波、Epoch、PSD、质量检查 |
| 传统模型 | `csp.py`, `lda.py`, `csp_model.py` | 手工算法与可解释基线 |
| 深度学习 | `eegnet.py`, `eegnet_training.py` | PyTorch EEGNet、训练和推理 |
| 评估 | `evaluation.py`, `multi_subject_benchmark.py` | 跨运行评估、Accuracy、Macro-F1、混淆矩阵 |
| 服务 | `api_app.py`, `fullstack_app.py` | REST、WebSocket、静态页面和后台任务 |
| 持久化 | `database.py` | SQLite 实验记录 |
| 可观测性 | `observability.py` | 运行环境、P50/P95/P99 和吞吐量 |
| 前端 | `frontend/*.html` | Canvas 波形、质量、模型和系统页面 |

## 实时序列

```mermaid
sequenceDiagram
    participant UI as Browser UI
    participant API as FastAPI/WebSocket
    participant Source as EEGPacketSource
    participant Model as CSP+LDA
    participant DB as SQLite

    UI->>API: GET /api/sources
    API-->>UI: available and planned sources
    UI->>API: WS /ws/stream?source=...
    API->>Source: create source adapter
    API-->>UI: device metadata
    loop every ~100 ms
        Source-->>API: EEG packet + timestamp
        API-->>UI: signal packet
    end
    API->>Model: predict 4-second epoch
    Model-->>API: label + latency
    API-->>UI: prediction event
    UI->>API: GET /api/experiments
    API->>DB: query runs
    DB-->>API: experiment records
    API-->>UI: JSON records
```

## 数据形状

```text
连续原始 EEG
  → 事件切分
Epoch batch: trials × 64 channels × ~641 samples
  → CSP 空间滤波与 log-variance
Feature batch: trials × 6 components
  → LDA
Prediction: left_hand / right_hand
```

采样率为 160 Hz，Epoch 约 4 秒。MNE 的时间端点策略可能使样本数包含末端采样点，因此代码不应把 640/641 写死在多处。

## 数据源抽象

`EEGPacketSource` 负责生成统一包结构：

```text
source_id, device_id, sequence, timestamp_ms,
channels, values_uv, signal_quality
```

当前实现：

- `PhysioNetReplaySource`：EDF 真实数据回放。
- `MockHardwareSource`：相同真实信号 + 模拟设备协议。
- 未来 `LSLHardwareSource`：从 LSL 或 SDK 读取连续原始 EEG。

模型服务不应依赖具体 USB/蓝牙 SDK；设备差异由适配器处理。但通道、参考和采样率变化仍要求重新训练或提供明确的模型兼容策略。

## 评估边界

- 划分单位是运行，不是随机窗口。
- 每个被试单独训练和测试；当前不是跨被试泛化模型。
- benchmark JSON 保存聚合结果，原始 EDF、数据库和权重不进入 Git。
- 模型比较必须使用相同数据划分和指标。

## 部署边界

当前适合单机演示。Docker 镜像包含服务代码和小型实验摘要；真实 EDF 首次使用时下载。若扩展为多人系统，需要将 SQLite 替换为支持并发的数据库，把 EEG 文件放到对象存储，并加入认证、任务队列、数据版本和访问审计。
