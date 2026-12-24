# OpenPCB · PCB Design Skill

[中文](README.md) · [Skill](skills/openpcb/SKILL.md) · [Worked example in Chinese](examples/controller.md)

Turn a board idea into a design review you can resume in ChatGPT or Codex. The skill follows your language. The bundled reference notes and some CLI messages are in Chinese.

**v0.1.0** covers requirements, architecture, reference selection, parts, schematic connectivity, placement, routing constraints and verification planning. Use it without CAD software. The project has no built-in general-purpose CAD generator or autorouter. No fabricated board is claimed.

## Try it

Open this repository in Codex and ask the following.

```text
Read skills/openpcb/SKILL.md. Draft a two-layer STM32 monitor with a 12 V
input, an OLED, a humidity sensor and a serial link to a computer.
Cover all eight stages. Label assumptions, list logical nets and identify
the three questions most likely to change the board. Reply in English.
```

In ChatGPT, upload the skill instructions and any needed references, then request the same task. To reuse it locally, copy the entire skills/openpcb directory into ~/.agents/skills/ or your project's .agents/skills/ directory. Check for existing files first. Invoke it with `$openpcb` in Codex.

Try changing the cable length to 20 m. Ask for a review of the physical interface, protection, placement, return path and link tests. Preserve decisions unrelated to the change.

## Optional local checks

Python 3.10+, standard library only. Run from the project root.

```sh
python skills/openpcb/scripts/start.py work/demo --name Demo --brief "STM32 sensor board"
python skills/openpcb/scripts/i2c.py skills/openpcb/assets/i2c-led.json
python skills/openpcb/scripts/i2c.py examples/conflict.json
python -m unittest discover -s tests -v
```

The calculator handles one narrow 3.3 V I²C/LED example. Exit code 0 means a draft, 2 means blocked and 1 means file or top-level input failure. The conflict example intentionally returns 2. Review the assumptions in [the calculator notes](skills/openpcb/references/calculator.md).

Use real reports for claims about ERC, DRC, fabrication or bench tests. For contributions, include the smallest example that reproduces a design issue and avoid confidential material.
