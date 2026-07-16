# NeuroFlow 使用手册

## 1. 环境要求

- Python 3.11 或更高版本
- Windows PowerShell（本地脚本）或 Docker
- 首次下载公开 EEG 时需要网络连接

## 2. 安装

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 3. 启动服务

```powershell
.\run_fullstack.ps1
```

默认地址为 `http://127.0.0.1:8020/`。服务启动后，PowerShell 窗口需要保持运行。

## 4. 实时推理页面

1. 打开首页。
2. 在“数据源”中选择 `PhysioNet 真实数据回放` 或 `模拟脑电设备`。
3. 点击“连接并开始”。
4. 页面显示 C3、Cz、C4 波形、设备状态、预测标签和推理延迟。
5. 点击“停止”可中断当前回放。

`mock_hardware` 只模拟设备传输格式，信号仍来自公开数据。

## 5. 数据质量页面

访问 `http://127.0.0.1:8020/quality`：

1. 选择 Subject 1–5。
2. 查看通道数量、试次数量和采样率。
3. 检查平坦通道、异常方差、超阈值振幅和工频比例。
4. 查看 C3、Cz、C4 的功率谱。

`review` 表示至少一项启发式规则需要检查，不等同于临床异常。

## 6. 模型与系统页面

- `/static/real.html`：显示 CSP+LDA 和 EEGNet 的结果。
- `/system`：显示组件链路、运行环境和 P50/P95/P99 延迟。
- `/docs`：查看 REST API 的 Swagger 文档。

## 7. 常用脚本

| 脚本 | 用途 |
| --- | --- |
| `scripts/download_subjects.py` | 下载公开 EEG |
| `scripts/run_real_csp.py` | 运行单被试 CSP+LDA 实验 |
| `scripts/run_real_eegnet.py` | 运行单被试 EEGNet 实验 |
| `scripts/run_multi_benchmark.py` | 运行多被试对比 |
| `scripts/train_eegnet.py` | 生成测试用 EEGNet checkpoint |
| `scripts/check_websocket.py` | 检查 WebSocket 连通性 |

## 8. 数据与生成文件

- `data/`：下载的 EDF、MNE 配置和 SQLite 数据库。
- `models/*.pt`：模型权重。
- `outputs/*.log`：运行日志。
- `outputs/*.json`：实验摘要。

原始数据、数据库、日志和模型权重已在 `.gitignore` 中排除。

## 9. 常见问题

### 页面无法打开

确认 PowerShell 中的服务仍在运行，并检查 `http://127.0.0.1:8020/api/health`。

### 首次质量报告较慢

首次访问需要下载并读取公开 EDF，后续请求会使用本地缓存。

### EEGNet 推理提示缺少 checkpoint

运行：

```powershell
.\.venv\Scripts\python.exe scripts\train_eegnet.py
```

### 真实设备无法直接使用现有模型

现有模型固定使用 PhysioNet 的通道、采样率和参考方式。不同设备需要通道映射、连续缓冲、质量监控和重新训练。

## 10. 停止服务

在运行服务的 PowerShell 窗口按 `Ctrl+C`。
