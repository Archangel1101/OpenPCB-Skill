# OpenPCB · PCB Design Skill

**把一句硬件需求变成可逐项评审的电路设计。**

[English](README.en.md) · [看一次完整示范](examples/controller.md) · [查看 Skill](skills/openpcb/SKILL.md) · [贡献案例](CONTRIBUTING.md)

面向 ChatGPT、Codex 和支持 Agent Skills 的工具。中文和英文都可以提需求。只用对话就能开始，想跑示例再装 Python。

> **v0.1.0 · 设计草案与评审**
> 能输出模块图、器件候选、连接表、布局分区、布线约束和验证计划。没有内置通用 CAD 引擎，尚无实物打样结论。

## 一分钟试用

在 Codex 中打开本仓库，粘贴下面这段话。无需先安装到全局。

```text
读 skills/openpcb/SKILL.md，按里面的流程帮我做一块 12 V 输入的 STM32 双层板。
测温湿度，显示在 OLED 上，再通过串口发给电脑。
先给全流程草案。未知条件列为假设，告诉我最值得先确认的三件事。
```

当用户补充「电脑距离控制板 20 米」这一需求后，OpenPCB 会重新评估通信方案，并同步检查相关的器件选型、原理图、PCB 布局及布线设计。

| 设计项 | 原先的草案 | 需要重新考虑的内容 |
|---|---|---|
| 通信 | 近距离 USB 转串口模块 | 比较外接转换器、差分链路和已有现场接口 |
| 原理图 | MCU 的 TX、RX 和 GND | 若选半双工 RS-485，补收发器、方向控制和端口防护 |
| 布局 | 串口排针放在板边 | 根据线缆入口重新安排保护器件和接线空间 |
| 验收 | 桌面连通性 | 用实际线缆、速率和干扰条件测错帧与丢帧 |

详情见[示例的第二版](examples/controller.md#r02)。这是设计推演，需用对端、速率与环境确认最终方案。

## 从需求到评审

```mermaid
flowchart TD
    A["01 需求与验收条件"] --> B["02 模块和接口"]
    B --> C["03 检索并比较参考设计"]
    C --> D["04 选型与参数计算"]
    D --> E["05 原理图连接"]
    E --> F["06 布局分区"]
    F --> G["07 布线约束"]
    G --> H["08 核对需求和证据"]
    H -->|更换器件| D
    H -->|新增需求| A
```

- **只问关键问题**。输入不完整时，先找会改变电路的条件。可以指定「先给草案，别等我回复」。
- **能追溯选择**。[参考卡](skills/openpcb/references/cards.json)记录来源、适用范围和需要重算的条件。新案例用[这张表](skills/openpcb/assets/case.md)沉淀。
- **支持接着做**。把结果存为 [design.md](skills/openpcb/assets/design.md)。下次让 AI 读取记录，说明变了什么、哪些原结论已失效。
- **按环境交付**。有 KiCad 工程及工具时，可让助手运行现有的 ERC 和 DRC。没有工具时交付连接表及检查计划。每项检查附状态。

## 安装和调用

**ChatGPT**　将 [SKILL.md](skills/openpcb/SKILL.md) 上传到对话，要求「按这份工作流执行」。使用参考资料时一并提供相应文件。仅上传文本不会授予软件或本地工程访问权限。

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

## 可选的本地工具

Python 3.10+，只用标准库。Windows 若没有 python 命令，可尝试 py -3。运行位置为仓库根目录。

```sh
python skills/openpcb/scripts/start.py work/demo --name Demo --brief "STM32 sensor board"
python skills/openpcb/scripts/i2c.py skills/openpcb/assets/i2c-led.json
python skills/openpcb/scripts/i2c.py examples/conflict.json
python -m unittest discover -s tests -v
```

第一条创建不会覆盖旧文件的设计记录。第二条在给定假设下得到每线 4.7 kΩ、典型上升时间约 398 ns。第三条是故意设计的失败用例，应返回 `BLOCKED` 和退出码 2，因为两台设备共用地址 0x3C。[输入格式与计算边界](skills/openpcb/references/calculator.md)

## 后续计划

- [x] v0.1 · 八阶段工作流、示例、参考资料、局部计算与回归测试
- [ ] v0.2 · 结构化 BOM 及符号引脚和封装焊盘对照
- [ ] v0.3 · 从一个受约束的模块生成可编辑 KiCad 工程，保存规则检查报告
- [ ] v0.4 · 布局、布线实验与可复查的实测记录

首批贡献欢迎提交一个实际设计问题、一个会失败的输入或一张带来源的案例卡。请先看[贡献指南](CONTRIBUTING.md)。
