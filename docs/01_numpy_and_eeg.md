# 01. EEG 数据结构与 NumPy

## 数据形状

NeuroFlow 使用以下三维结构：

```text
(trials, channels, time_points)
```

例如 `(10, 3, 1000)` 表示 10 个试次、3 个通道和每通道 1000 个采样点。采样率为 250 Hz 时，1000 点对应 4 秒。

## axis 参数

```python
eeg.mean(axis=0)  # (channels, time_points)
eeg.mean(axis=1)  # (trials, time_points)
eeg.mean(axis=2)  # (trials, channels)
```

被聚合的维度会从输出形状中消失。

## 实践步骤

1. 将 `SignalConfig.trials` 改为 5，检查页面中的数据形状。
2. 将 `duration_seconds` 改为 2，确认采样点数量变化。
3. 在 `signal.py` 中检查单个试次的 `shape`。
4. 比较 `preprocessing.py` 标准化前后的均值和标准差。

## 验证清单

- EEG 数组保持 `trials × channels × time_points` 顺序。
- `axis=2` 对应时间维。
- `time_points = sampling_rate × duration_seconds`。
