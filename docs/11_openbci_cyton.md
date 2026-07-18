# OpenBCI Cyton 实时接入

这一页说明如何把 OpenBCI Cyton 作为 NeuroFlow 的实时 EEG 数据源。当前实现只负责采集、质量状态和波形转发，Cyton 专用模型需要后续使用同一导联采集数据后再训练。

## 1. 可选依赖

在 NeuroFlow 根目录运行：

~~~powershell
./.venv/Scripts/pip.exe install -r requirements-hardware.txt
~~~

不安装这个依赖不会影响 PhysioNet 回放和模拟设备。

## 2. 配置串口

先按照设备厂商说明完成采集板、USB Dongle、电池和电极的准备，并在设备厂商软件中确认能看到原始 EEG 波形。然后在启动 NeuroFlow 的同一个 PowerShell 窗口中设置串口：

~~~powershell
$env:NEUROFLOW_CYTON_SERIAL_PORT = "COM3"
$env:NEUROFLOW_CYTON_CHANNELS = "C3,Cz,C4,P3,P4,O1,O2,Fz"
./run_fullstack.ps1
~~~

COM3 只是示例，以 Windows 设备管理器显示的串口为准。通道名称必须正好填写 8 个；不填写时系统使用 CH1 到 CH8。

启动后访问 http://127.0.0.1:8020/，数据源列表中的“OpenBCI Cyton 实时设备”在 BrainFlow 和串口都配置好后会变为可选。

## 3. 软件数据链

~~~text
Cyton → BrainFlow → BrainFlowCytonSource → FastAPI WebSocket → Vue 波形
                                      └→ 统一 values_uv 数据包
~~~

适配器会把设备数据整理为统一数据包：

~~~json
{
  "source_id": "openbci_cyton",
  "device_id": "OPENBCI-CYTON",
  "sampling_rate": 250,
  "channels": ["C3", "Cz", "C4"],
  "values_uv": [["..."]],
  "signal_quality": "good"
}
~~~

页面目前显示配置通道中的前 3 个通道。8 个通道全部保留在设备配置中，方便后续做质量分析和模型训练。

## 4. 为什么暂时不显示预测结果

现有演示模型基于 PhysioNet 的 64 通道、160 Hz 数据训练，不能直接接收 Cyton 的 8 通道、250 Hz 数据。真实设备模式会明确显示 not_calibrated，避免把不匹配的模型结果误当成有效结论。

后续应按固定的 Cyton 通道配置采集带标签数据，再建立：

~~~text
Cyton 8 通道 → 统一采样率和滤波 → 4 秒窗口 → CSP/LDA 或 EEGNet → 实时预测
~~~

## 5. 安全边界

- 只使用经过实验室或厂商说明验证的 EEG 采集设备；不要把自制 ADS1299 电路直接连接人体。
- 按设备说明使用电池、电极、参考和偏置连接，不把人体电极接到电脑地线或未知电源。
- 本项目是科研演示和软件工程原型，不用于诊断、治疗或医疗决策。
- 如果用于受试者实验，应遵守导师、实验室和机构的知情同意及伦理要求。

