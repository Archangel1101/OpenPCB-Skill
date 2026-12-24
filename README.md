![OpenPCB · PCB Design Skill](docs/media/cover.webp)

<p align="center"><strong>在 ChatGPT 或 Codex 里，从一句硬件需求开始，逐步完成 PCB 设计草案和评审。</strong></p>

<p align="center">
  <a href="README.en.md">English</a> ·
  <a href="#一分钟试用">一分钟试用</a> ·
  <a href="examples/controller.md">STM32 完整案例</a> ·
  <a href="skills/openpcb/SKILL.md">查看 Skill</a> ·
  <a href="https://github.com/Archangel1101/OpenPCB-Skill/archive/refs/heads/main.zip">下载项目</a>
</p>

## OLED 和传感器的 I²C 地址冲突了，怎么办？

<picture>
  <source media="(max-width: 640px)" srcset="docs/media/demo-zh-small.gif">
  <img src="docs/media/demo-zh.gif" width="100%" alt="I²C 检查结果回放。两个设备都用 0x3C 时暂停选型。传感器改用 0x44 后，100 kHz 时每线加 4.7 kΩ，400 kHz 时改为 3.3 kΩ。">
</picture>

**[试试交互演示](examples/demo.html)** · 点击 GitHub 文件页的 **Download raw file**，用浏览器打开下载的 HTML。无需安装软件，离线可用。

试着把传感器地址从 `0x3C` 换成 `0x44`，再把总线从 100 kHz 提到 400 kHz。假设模块没有自带上拉电阻，使用 **4.7 kΩ** 时的预计上升时间为 398 ns，超过了新的 300 ns 上限。脚本改选 **3.3 kΩ** 后，预计上升时间缩短到 280 ns。

动图回放了 [I²C 脚本](skills/openpcb/scripts/i2c.py)的计算结果。交互页内置 [8 组可复算的输入和结果](examples/demo.py)。示例假设 3.3 V、每线 100 pF，地址仅作演示。实际器件能否改址要查数据手册。

## 一分钟试用

在 **ChatGPT** 上传 [SKILL.md](skills/openpcb/SKILL.md)，或在 **Codex** 打开本仓库，粘贴下面的需求。

```text
按 OpenPCB 的 SKILL.md 帮我设计一块 12 V 输入的 STM32 双层板。
测温湿度，显示在 OLED 上，再通过串口发给电脑。
先给完整草案，标明假设，列出最值得先确认的三件事。
```

当用户补充「电脑距离控制板 20 米」这一需求后，OpenPCB 会重新评估通信方案，并同步检查相关的器件选型、原理图、PCB 布局及布线设计。

| 设计项 | 原先的草案 | 需要重新考虑的内容 |
|---|---|---|
| 通信 | 近距离 USB 转串口模块 | 比较外接转换器、差分链路和已有现场接口 |
| 原理图 | MCU 的 TX、RX 和 GND | 若选半双工 RS-485，补收发器、方向控制和端口防护 |
| 布局 | 串口排针放在板边 | 根据线缆入口重新安排保护器件和接线空间 |
| 验收 | 桌面连通性 | 用实际线缆、速率和干扰条件测错帧与丢帧 |

详见[示例的第二版](examples/controller.md#r02)。最终方案还要结合电脑端接口、通信速率和现场环境确定。

## 八个阶段会得到什么？

| 阶段 | 可评审的设计记录 |
| --- | --- |
| 01 需求 · 02 模块 | 把需求拆成验收条件，画出模块图，标明供电和信号接口。 |
| 03 参考设计 · 04 选型 | 结合[参考卡](skills/openpcb/references/cards.json)比较器件，记录选型依据、关键计算和待确认参数。 |
| 05 原理图 · 06 布局 | 逐条列出网络端点，再按板框、接口位置和关键回路划分布局区域。 |
| 07 布线 · 08 验证 | 给出走线顺序和回流路径，把每条需求对应到测点、判据和检查状态。 |

把结果保存为 [design.md](skills/openpcb/assets/design.md)，下次可以接着修改。要复用自己的设计经验，可以填一张[案例卡](skills/openpcb/assets/case.md)。

> **v0.1.0 · 设计草案与评审**
>
> 只用对话就能开始。有 KiCad 工程和相应工具时，可让助手运行 ERC 和 DRC。当前版本没有内置通用自动布线器，示例尚未打样验证。

## 安装和调用

支持中文和英文。用 ChatGPT 查阅参考资料时，请一并提供相关文件。仅上传工作流说明不会授予本地工程访问权限。

<details>
<summary><strong>安装到 Codex</strong> · Windows / macOS / Linux</summary>

**Codex**　复制整个 `skills/openpcb` 目录到个人目录的 `.agents/skills/` 下。已有同名目录时先比较内容。也可放进目标项目的 `.agents/skills/`。参见 [Codex 使用说明](https://developers.openai.com/codex/skills/)。

在本仓库根目录打开 Windows PowerShell，首次安装可用以下命令。

```powershell
$target = Join-Path $HOME '.agents/skills'
New-Item -ItemType Directory -Force -Path $target | Out-Null
if (Test-Path (Join-Path $target 'openpcb')) { throw 'openpcb already exists' }
Copy-Item -Recurse -Path './skills/openpcb' -Destination $target
```

macOS 或 Linux 可在本仓库根目录执行以下命令。

```sh
mkdir -p "$HOME/.agents/skills"
test ! -e "$HOME/.agents/skills/openpcb" && cp -R skills/openpcb "$HOME/.agents/skills/"
```

安装后，在支持显式调用的 Codex 客户端试试以下任一任务。

```text
$openpcb 我想做带 USB 供电和两路传感器的板子。先问关键问题，再给框图。
$openpcb 只审查附件的电源部分，给出定位、风险和修正建议，保留原文件。
$openpcb 读取 design.md。输入改为 9–16 V，哪些结论需要重算？
```

</details>

<details>
<summary><strong>在本地复算演示、创建设计记录或运行测试</strong> · Python 3.10+</summary>

只用标准库。在仓库根目录执行，Windows 若没有 `python` 命令，可尝试 `py -3`。

```sh
python examples/demo.py
python skills/openpcb/scripts/start.py work/demo --name Demo --brief "STM32 sensor board"
python skills/openpcb/scripts/i2c.py skills/openpcb/assets/i2c-led.json
python skills/openpcb/scripts/i2c.py examples/conflict.json
python -m unittest discover -s tests -v
```

第一条会复算 8 组输入并核对交互页。第二条创建设计记录，保留已有文件。第三条运行正常示例。第四条故意让两个设备共用 `0x3C`，预期返回 `BLOCKED` 和退出码 2。最后一条运行测试。详见[输入格式与计算边界](skills/openpcb/references/calculator.md)。

</details>

## 后续计划

- [x] v0.1 · 八阶段工作流、示例、参考资料、局部计算与回归测试
- [ ] v0.2 · 结构化 BOM 及符号引脚和封装焊盘对照
- [ ] v0.3 · 从一个受约束的模块生成可编辑 KiCad 工程，保存规则检查报告
- [ ] v0.4 · 布局、布线实验与可复查的实测记录

如果这个工作流对你有帮助，欢迎点 **Star** 收藏。也欢迎按[贡献指南](CONTRIBUTING.md)提交一个真实的设计问题、一个失败用例，或一张有出处的案例卡。

<p align="center">
  <a href="docs/media/openpcb.png"><img src="docs/media/openpcb.png" width="44" alt="OpenPCB Logo"></a><br>
  <a href="docs/media/openpcb.png">项目 Logo</a> · <a href="docs/media/social.jpg">分享封面</a>
</p>
