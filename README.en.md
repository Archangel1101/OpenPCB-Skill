![OpenPCB · PCB Design Skill](docs/media/cover.webp)

<p align="center"><strong>OpenPCB is a skill for AI-assisted PCB design.</strong><br>
Guide ChatGPT or Codex from a hardware brief through part selection, schematics, placement, routing and review.</p>

<p align="center">
  <a href="README.md">中文</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="examples/controller.md">STM32 example (中文)</a> ·
  <a href="skills/openpcb/SKILL.md">Read the skill</a> ·
  <a href="https://github.com/Archangel1101/OpenPCB-Skill/archive/refs/heads/main.zip">Download ZIP</a>
</p>

## Quick start

Upload [SKILL.md](skills/openpcb/SKILL.md) to ChatGPT or open this repository in Codex. Describe the board you want to design.

```text
Follow OpenPCB’s SKILL.md to design a two-layer STM32 board with a 12 V input.
Measure temperature and humidity, show both on an OLED and send the readings
to a computer over a serial link.
Break the design into modules, compare reference designs and select candidate parts.
Draft the schematic connections, placement and routing plan. Mark assumptions
and ask the three questions most likely to change the design. Reply in English.
```

## How would the AI design this board?

Here are excerpts from the [STM32 monitor design draft](examples/controller.md#r01). You can also ask for just one stage.

| Design stage | Example output |
| --- | --- |
| 01 Requirements · 02 Architecture | Map the power and signal paths between input protection, the regulator, the MCU, the sensor, the display and the serial interface. |
| 03 References · 04 Parts | Compare an onboard buck converter with an external module using [reference designs](skills/openpcb/references/cards.json). Shortlist STM32 variants with the required peripheral and debug interfaces. |
| 05 Schematic | List the endpoints of each net. The regulator feeds the MCU, display and sensor. The MCU’s TX connects to the adapter’s RX. |
| 06 Placement | Fix the display opening and connectors first. Place the regulator near the power inlet and the sensor on a ventilated edge away from heat sources. |
| 07 Routing | Plan the regulator’s input bypass loop and feedback trace first. Route power and signals, then check return paths. |
| 08 Verification | Specify power test points, reference measurements for the sensor and a check for dropped serial frames. Track outstanding tests. |

**Current scope** · Without EDA tools, the AI provides a connection table, placement plan and routing constraints. Editing a board and running ERC or DRC require access to the project and appropriate tools. This example is a design draft with no fabrication files or bench results.

<details>
<summary><strong>What changes when the computer is 20 metres away?</strong></summary>

Now add **“The computer is 20 metres away.”** In the [revised design](examples/controller.md#r02), OpenPCB revisits the interface while keeping the sensing and display requirements.

| Decision | Initial draft | Review after the change |
| --- | --- | --- |
| Interface | Desktop USB-to-serial adapter | Check the host port and compare differential link options. |
| Schematic | MCU serial pins and ground | For half-duplex RS-485, consider a transceiver, direction control and protection. |
| Layout | Header at the board edge | Revisit the cable entry, protection and return path. |
| Routing | Short serial traces | For a differential link, plan the pair and its return path. |
| Verification | Desktop link test | Check frame loss with the actual cable, data rate and interference. |

</details>

Save the work in [design.md](skills/openpcb/assets/design.md) to resume later. Use the [case template](skills/openpcb/assets/case.md) to document a design you want to reuse.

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
<summary><strong>Start a design record and run tests</strong> · Python 3.10+</summary>

Run from the project root. The first command creates a design record from the [template](skills/openpcb/assets/design.md) without overwriting existing files. The second runs the tests.

```sh
python skills/openpcb/scripts/start.py work/monitor --name Monitor --brief "STM32 sensor board"
python -m unittest discover -s tests -v
```

</details>

## Roadmap

- [x] v0.1 · Eight PCB design stages, an STM32 example, reference material and tests
- [ ] v0.2 · Structured BOM and symbol-to-footprint pin checks
- [ ] v0.3 · An editable KiCad project for a constrained module, with rule-check reports
- [ ] v0.4 · Placement and routing experiments with documented measurements

Star the project to find it again. To contribute, share a reproducible design issue or a reference with its source. Remove confidential details first. See [the contribution guide](CONTRIBUTING.md).

<p align="center">
  <a href="docs/media/openpcb.png"><img src="docs/media/openpcb.png" width="44" alt="OpenPCB logo"></a><br>
  <a href="docs/media/openpcb.png">Logo</a> · <a href="docs/media/social.jpg">Social preview</a>
</p>
