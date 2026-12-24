![OpenPCB · PCB Design Skill](docs/media/cover.webp)

<p align="center"><strong>Turn a hardware brief into a PCB design you can review and revise in ChatGPT or Codex.</strong></p>

<p align="center">
  <a href="README.md">中文</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="examples/controller.md">STM32 example (中文)</a> ·
  <a href="skills/openpcb/SKILL.md">Read the skill</a> ·
  <a href="https://github.com/Archangel1101/OpenPCB-Skill/archive/refs/heads/main.zip">Download ZIP</a>
</p>

## What if the OLED and sensor share an I²C address?

<picture>
  <source media="(max-width: 640px)" srcset="docs/media/demo-en-small.gif">
  <img src="docs/media/demo-en.gif" width="100%" alt="The I²C checker flags a conflict at 0x3C. With a sensor at 0x44, it suggests 4.7 kΩ per line at 100 kHz and 3.3 kΩ at 400 kHz.">
</picture>

**[Try the interactive demo](examples/demo.html)** · Choose **Download raw file**, open the HTML file in a browser and select **EN**. It works offline.

Change the sensor address from `0x3C` to `0x44`, then raise the bus speed from 100 to 400 kHz. With no existing pull-ups, **4.7 kΩ** gives an estimated rise time of 398 ns. That exceeds the new 300 ns limit. The checker suggests **3.3 kΩ** per line for an estimated 280 ns.

The animation replays results from the [I²C checker](skills/openpcb/scripts/i2c.py). The interactive page includes [eight precomputed cases](examples/demo.py) at 3.3 V and 100 pF per line. Addresses are illustrative. Check the actual device’s address options in its datasheet.

## Quick start

Upload [SKILL.md](skills/openpcb/SKILL.md) to ChatGPT or open this repository in Codex. Try this prompt.

```text
Follow the OpenPCB instructions in SKILL.md. Draft a two-layer STM32 board
with a 12 V input. Display temperature and humidity on an OLED and send
the readings to a computer over a serial link.
Cover all eight stages. Label assumptions and ask the three questions
most likely to change the design. Reply in English.
```

Now add **“The computer is 20 metres away.”** In the [revised design](examples/controller.md#r02), OpenPCB revisits the interface while keeping the sensing and display requirements.

| Decision | Initial draft | Review after the change |
| --- | --- | --- |
| Interface | Desktop USB-to-serial adapter | Check the host port and compare differential link options. |
| Schematic | MCU serial pins and ground | For half-duplex RS-485, consider a transceiver, direction control and protection. |
| Layout | Header at the board edge | Revisit the cable entry, protection and return path. |
| Verification | Desktop link test | Check frame loss with the actual cable, data rate and interference. |

## What the eight stages produce

| Stages | Design record |
| --- | --- |
| 01 Requirements · 02 Architecture | Acceptance criteria, a block diagram and power and signal interfaces. |
| 03 References · 04 Parts | [Reference designs](skills/openpcb/references/cards.json), selection criteria, calculations and open questions. |
| 05 Schematic · 06 Placement | A net-by-net connection table, functional zones and physical constraints. |
| 07 Routing · 08 Verification | Routing priorities, return paths, test points and a checklist tied to the requirements. |

Save the work in [design.md](skills/openpcb/assets/design.md) to resume later. Use the [case template](skills/openpcb/assets/case.md) to document a design you want to reuse.

> **v0.1.0 · Drafts and design reviews**
>
> Start with a conversation. With access to a KiCad project and the required tools, the assistant can run ERC and DRC. OpenPCB has no built-in general-purpose CAD generator or autorouter. The example has not been fabricated or bench-tested.

## Setup

Ask in English or Chinese. Some reference material and command output are in Chinese. In ChatGPT, attach any references you want to use along with the instructions.

<details>
<summary><strong>Install for Codex</strong> · Windows / macOS / Linux</summary>

Copy the entire `skills/openpcb` folder into `~/.agents/skills/` or your project's `.agents/skills/` directory. Check for existing files first. See the [Codex documentation](https://developers.openai.com/codex/skills/).

Run the appropriate command from the repository root. On Windows, use PowerShell.

```powershell
$target = Join-Path $HOME '.agents/skills'
New-Item -ItemType Directory -Force -Path $target | Out-Null
if (Test-Path (Join-Path $target 'openpcb')) { throw 'openpcb already exists' }
Copy-Item -Recurse -Path './skills/openpcb' -Destination $target
```

On macOS or Linux, use a shell.

```sh
mkdir -p "$HOME/.agents/skills"
test ! -e "$HOME/.agents/skills/openpcb" && cp -R skills/openpcb "$HOME/.agents/skills/"
```

In Codex, try this request after installation.

```text
$openpcb Read design.md. The supply range is now 9–16 V. What needs recalculating?
```

</details>

<details>
<summary><strong>Reproduce the demo and run tests</strong> · Python 3.10+</summary>

Run from the project root. Only the standard library is required.

```sh
python examples/demo.py
python skills/openpcb/scripts/start.py work/demo --name Demo --brief "STM32 sensor board"
python skills/openpcb/scripts/i2c.py skills/openpcb/assets/i2c-led.json
python skills/openpcb/scripts/i2c.py examples/conflict.json
python -m unittest discover -s tests -v
```

The first command checks all eight results against the HTML file. The second starts a design record without overwriting an existing one. The next two run a valid draft and an intentional address conflict. The final command runs the test suite.

The calculator covers one specific 3.3 V I²C/LED circuit. Exit code 0 means a draft, 2 means blocked and 1 means a file or top-level input error. The conflict example should return 2. See the [calculator notes](skills/openpcb/references/calculator.md).

</details>

## Roadmap

- [x] v0.1 · Eight design stages, worked examples, reference material, calculations and tests
- [ ] v0.2 · Structured BOM and symbol-to-footprint pin checks
- [ ] v0.3 · An editable KiCad project for a constrained module, with rule-check reports
- [ ] v0.4 · Placement and routing experiments with documented measurements

Star the project to find it again. To contribute, share a reproducible design issue or a reference with its source. Remove confidential details first. See [the contribution guide](CONTRIBUTING.md).

<p align="center">
  <a href="docs/media/openpcb.png"><img src="docs/media/openpcb.png" width="44" alt="OpenPCB logo"></a><br>
  <a href="docs/media/openpcb.png">Logo</a> · <a href="docs/media/social.jpg">Social preview</a>
</p>
