# 05. 公开 EEG 数据

## 数据设置

项目使用 PhysioNet EEG Motor Movement/Imagery：

- Run 4：左手/右手运动想象。
- Run 8：左手/右手运动想象。
- Run 12：左手/右手运动想象。

Run 4 和 Run 8 用于训练，Run 12 用于测试。按运行划分比随机混合 trial 更适合检查跨运行泛化。

## 处理链路

```text
EDF → MNE 读取 → 通道标准化 → 8–30 Hz → 0–4 s Epoch
    → CSP + LDA → Run 12 评估
```

## 运行

```powershell
.\.venv\Scripts\python.exe scripts\download_real_eeg.py
.\.venv\Scripts\python.exe scripts\run_real_csp.py
```

结果保存到 `outputs/real_csp_subject_1.json`。

## 验证清单

- 相邻窗口不随机分配到训练和测试两侧。
- CSP 只在训练数据上拟合。
- 运行编号、事件标签、采样率和通道顺序记录在结果中。
- 真实数据指标与模拟数据指标分开报告。
