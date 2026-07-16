# NeuroFlow 项目范围

## 目标

NeuroFlow 用于验证运动想象 EEG 的数据质量、分类评估和在线服务链路。系统覆盖公开数据读取、预处理、模型对比、实时回放、实验记录和浏览器可视化。

## 当前包含

- PhysioNet EEG Motor Movement/Imagery 数据读取。
- 8–30 Hz 滤波和 4 秒 Epoch。
- 通道、振幅、工频、标签和功率谱质量检查。
- CSP+LDA 与 EEGNet。
- 5 位被试跨运行 benchmark。
- FastAPI、REST、WebSocket 和 OpenAPI。
- SQLite 实验记录。
- 可插拔数据源与模拟设备协议。
- Docker 配置、自动测试和 CI。

## 当前不包含

- 医疗诊断或临床决策。
- 真实 EEG 硬件驱动。
- 跨被试通用模型。
- 用户认证和多人权限。
- 原始 EEG 云端存储。
- 高风险实体设备控制。

## 实验协议

```text
数据集：PhysioNet EEG Motor Movement/Imagery
训练：Run 4 + Run 8
测试：Run 12
频带：8–30 Hz
任务：left_hand / right_hand
指标：Accuracy、Macro-F1、混淆矩阵
```

## 验收检查

- 所有模型使用相同数据边界。
- 测试运行不参与参数选择。
- 数据质量页面可以生成 5 位被试报告。
- 两个可用数据源可通过 WebSocket 发送数据包。
- 实验结果可写入和读取 SQLite。
- 本地与 GitHub Actions 测试通过。

## 后续工作

1. 增加跨被试验证、置信区间和统计检验。
2. 增加 LSL 或厂商 SDK 设备适配器。
3. 增加校准流程和模型版本管理。
4. 将单机存储扩展为多人部署架构。
