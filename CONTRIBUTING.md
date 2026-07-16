# Contributing to NeuroFlow

感谢你对 NeuroFlow 的兴趣。项目优先接受能够提高可复现性、信号处理正确性、评估可信度和硬件兼容性的改进。

## 开始之前

1. 通过 Issue 描述问题、数据、预期行为和验证方式。
2. 医疗或性能相关结论必须说明数据集、被试、划分协议和指标。
3. 不提交包含个人身份信息、未授权人体数据或大体积原始 EEG 的文件。

## 本地开发

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH="backend"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Pull Request 要求

- 一个 PR 只解决一个明确问题。
- 新功能包含测试或清晰的人工验证步骤。
- 算法改动报告相同划分下的 Accuracy、Macro-F1 和混淆矩阵。
- UI 改动说明影响的页面和交互。
- 不夸大科研结果；明确模拟数据、回放数据和真实采集的区别。

## 代码风格

- Python 使用类型注解、简短 docstring 和可测试的小函数。
- 设备 SDK 代码放在独立适配器中，不污染模型和 WebSocket 业务逻辑。
- 不在代码中写死个人目录、密钥或设备序列号。
