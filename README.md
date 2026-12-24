![OpenPCB · PCB Design Skill](docs/media/cover.webp)

<p align="center"><strong>OpenPCB 是一个让 AI 帮你画 PCB 的 Skill。</strong><br>
从需求拆解和器件选型，到原理图、PCB 布局、布线和设计检查。</p>

<p align="center">
  <a href="README.en.md">English</a> ·
  <a href="#一分钟试用">一分钟试用</a> ·
  <a href="examples/controller.md">STM32 完整案例</a> ·
  <a href="skills/openpcb/SKILL.md">查看 Skill</a> ·
  <a href="https://github.com/Archangel1101/OpenPCB-Skill/archive/refs/heads/main.zip">下载项目</a>
</p>

## 一分钟试用

在 **ChatGPT** 上传 [SKILL.md](skills/openpcb/SKILL.md)，或在 **Codex** 打开本仓库，直接告诉 AI 你想画什么板。

```text
按 OpenPCB 的 SKILL.md 帮我画一块 12 V 供电的 STM32 双层板。
采集温湿度，在 OLED 上显示，再通过串口发给电脑。
先拆分模块，参考已有设计选型，再给出原理图连接、器件布局和走线方案。
标出待确认的参数，列出画板前最值得先确认的三个问题。
```

## AI 会怎样设计这块板？

下面是 [STM32 温湿度板设计草案](examples/controller.md#r01)的节选。你也可以只让 AI 处理其中一个阶段。

| 设计阶段 | 这块板的设计草案 |
| --- | --- |
| 01 需求 · 02 模块 | 将整板拆成输入保护与降压、STM32 主控、温湿度采集、显示和串口通信模块，画出供电与信号框图。 |
| 03 参考设计 · 04 选型 | 对照[原厂参考设计](skills/openpcb/references/cards.json)，比较板载降压和外接电源模块。根据外设和调试接口需求筛选 STM32 型号。 |
| 05 原理图 | 从电源入口开始逐网列出连接关系。例如，降压输出接主控、显示和传感器的供电端，主控 TX 接串口转换器 RX。 |
| 06 PCB 布局 | 先固定屏幕开窗与连接器位置。降压电路靠近电源入口，温湿度传感器放在通风板边，远离热源。 |
| 07 布线 | 优先规划降压输入旁路回路和反馈线，再安排电源与信号走线，检查回流路径。 |
| 08 验证 | 按需求列出电源测点、传感器对比测试和串口丢帧检查，记录哪些项目还未验证。 |

**当前能力**　没有可用的 EDA 工具时，AI 会给出连接表、布局分区和布线约束。要直接编辑工程或运行 ERC、DRC，需要提供相应的工程和工具。这个示例是设计草案，尚未生成制板文件或打样。

<details>
<summary><strong>需求变更后怎么改板？以 20 米通信距离为例</strong></summary>

当用户补充「电脑距离控制板 20 米」这一需求后，OpenPCB 会重新评估通信方案，并同步检查相关的器件选型、原理图、PCB 布局及布线设计。

| 设计项 | 原先的草案 | 需要重新考虑的内容 |
|---|---|---|
| 通信 | 近距离 USB 转串口模块 | 比较外接转换器、差分链路和已有现场接口 |
| 原理图 | MCU 的 TX、RX 和 GND | 若选半双工 RS-485，补收发器、方向控制和端口防护 |
| 布局 | 串口排针放在板边 | 根据线缆入口重新安排保护器件和接线空间 |
| 布线 | 短线串口信号 | 若采用差分链路，重新规划差分对和回流路径 |
| 验收 | 桌面连通性 | 用实际线缆、速率和干扰条件测错帧与丢帧 |

详见[示例的第二版](examples/controller.md#r02)。最终方案还要结合电脑端接口、通信速率和现场环境确定。

</details>

把结果保存为 [design.md](skills/openpcb/assets/design.md)，下次可以接着修改。要复用自己的设计经验，可以填一张[案例卡](skills/openpcb/assets/case.md)。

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
<summary><strong>创建设计记录和运行测试</strong> · Python 3.10+</summary>

在仓库根目录执行以下命令。第一条会按[设计模板](skills/openpcb/assets/design.md)创建项目记录，保留已有文件。第二条运行测试。Windows 也可用 `py -3`。

```sh
python skills/openpcb/scripts/start.py work/monitor --name Monitor --brief "STM32 sensor board"
python -m unittest discover -s tests -v
```

</details>

## 后续计划

- [x] v0.1 · 八阶段 PCB 设计工作流、STM32 设计案例、参考资料与回归测试
- [ ] v0.2 · 结构化 BOM 及符号引脚和封装焊盘对照
- [ ] v0.3 · 从一个受约束的模块生成可编辑 KiCad 工程，保存规则检查报告
- [ ] v0.4 · 布局、布线实验与可复查的实测记录

如果这个工作流对你有帮助，欢迎点 **Star** 收藏。也欢迎按[贡献指南](CONTRIBUTING.md)提交一个真实的设计问题、一个失败用例，或一张有出处的案例卡。

<p align="center">
  <a href="docs/media/openpcb.png"><img src="docs/media/openpcb.png" width="44" alt="OpenPCB Logo"></a><br>
  <a href="docs/media/openpcb.png">项目 Logo</a> · <a href="docs/media/social.jpg">分享封面</a>
</p>
