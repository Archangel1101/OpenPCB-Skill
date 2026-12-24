"""Screen one I2C and LED example. No CAD backend is required."""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEYS = set("project brief profile rail_v bus_khz line_pf external_pullups_ohm "
           "ports led_channels other_requirements open_questions assumptions".split())
CANDIDATES = (4700, 3300, 2200, 1800, 1500, 1200, 1000, 6800, 10000)
BUS = ['GND', '3V3', 'SCL', 'SDA']
RES = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
LED = 'LED_THT:LED_D3.0mm'


def number(x):
    return type(x) in (int, float) and 0 < x <= 1e9 and math.isfinite(x)


def line(x):
    return isinstance(x, str) and x.strip() and len(x) <= 1500 and all(c.isprintable() for c in x)


def parallel(items):
    return 1 / sum(1 / r for r in items)


def pulls(khz, pf, external):
    # Each entry means a matched SDA/SCL pair. Try no added resistors first.
    target = {100: 1000, 400: 300}[khz]
    lo = (3.3 - 0.4) / 0.003
    hi = target * 1000 / (0.8473 * pf)
    for add in (None, *CANDIDATES):
        rs = external + ([add] if add else [])
        if not rs:
            continue
        eq = parallel(rs)
        if lo <= eq * 0.99 and eq * 1.01 <= hi:
            return dict(min_ohm=round(lo, 1), max_ohm=round(hi, 1),
                        added_ohm = add, effective_ohm = round(eq, 1),
                        rise_ns = round(.8473 * eq * pf / 1000, 2),
                        worst_rise_ns = round(.8473 * eq * 1.01 * pf / 1000, 2),
                        limit_ns = target)
    raise ValueError(f'所列候选无可行上拉组合。等效电阻需落在 {lo:.1f}–{hi:.1f} Ω 且留出 1% 公差。请核实已有上拉、电容和速率。')


def make_parts(spec, calc):
    out = []

    def add(ref, value, lib, fp, pins, part):
        out.append(dict(ref=ref, value=value, symbol=lib, footprint=fp, pins=pins, part=part))

    leds = spec['led_channels']
    for i in range(len(spec['ports']) + 1):
        pins = BUS + ([f'IO{n + 1}' for n in range(leds)] if not i else [])
        size = f'01x{len(pins):02d}'
        add(f'J{i + 1}', 'HOST' if not i else f'I2C_{i}', 'Connector_Generic:Conn_' + size,
            'Connector_PinHeader_2.54mm:PinHeader_1x' + size[-2:] + '_P2.54mm_Vertical',
            pins, '2.54 mm 单排直针，长度按引脚数')
    if calc['added_ohm']:
        val = f"{calc['added_ohm'] / 1000:g}k"
        for i, s in enumerate(BUS[2:], 1):
            add(f'R{i}', val, 'Device:R', RES, [s, '3V3'], '1% 轴向 1/4 W')
    for i in range(1, leds + 1):
        add(f'R{i + 2}', '820', 'Device:R', RES, [f'IO{i}', f'K{i}'], '1% 轴向 1/4 W')
        add(f'D{i}', 'RED', 'Device:LED', LED, [f'K{i}', '3V3'], 'Kingbright WP710A10LID 候选')
    return out


def plan(s):
    if not isinstance(s, dict):
        raise ValueError('输入顶层应为 JSON 对象。')
    issues, modules = [], []
    p = dict(status='BLOCKED', issues=issues, modules=modules, cards=[], parts=[])
    if set(s) != KEYS:
        issues.append('请按样例核对字段，缺失或多余项为 ' + ', '.join(sorted(KEYS ^ set(s))))
        return p
    for key in ('project', 'brief', 'profile'):
        if not line(s[key]):
            issues.append(f'{key} 应为单行文本。')
    for key in ('other_requirements', 'open_questions', 'assumptions'):
        if not isinstance(s[key], list) or not all(line(v) for v in s[key]):
            issues.append(f'{key} 应为单行文本数组。')
    if issues:
        return p
    modules.extend(s['other_requirements'])
    if type(s['led_channels']) is int and s['led_channels'] in (1, 2):
        modules.append(f"{s['led_channels']} 路指示灯")
    issues.extend(s['open_questions'])
    if s['profile'] != 'i2c-led-v1':
        issues.append('此计算器仅覆盖 i2c-led-v1。其余部分使用通用流程继续设计。')
        return p
    modules.insert(0, '外部主机供电与单总线 I²C 分接')
    if s['other_requirements']:
        issues.append('存在模板外需求，禁止静默省略模块。')
    if s['rail_v'] != 3.3:
        issues.append('仅支持 3.3 V 供电和信号，板上没有稳压器或电平转换。')
    if type(s['led_channels']) is not int or s['led_channels'] not in (1, 2):
        issues.append('请选择 1 或 2 路低有效 LED。')
    if type(s['bus_khz']) is not int or s['bus_khz'] not in (100, 400):
        issues.append('请确认速率为 100 或 400 kHz。')
    pf = s['line_pf']
    if not number(pf) or not 1 <= pf <= 400:
        issues.append('每根线的电容上限需在 1–400 pF，包含引线与所有模块。')
    ext = s['external_pullups_ohm']
    if not isinstance(ext, list) or not all(number(v) and v >= 1 for v in ext):
        issues.append('核对主板和模块的上拉电阻。每对填写一个 Ω 值，确实没有才填 []。')
    ports = s['ports']
    if not isinstance(ports, list) or not 1 <= len(ports) <= 2:
        issues.append('需要 1 或 2 个 I²C 端口及其 7 位地址。')
    else:
        used = set()
        for i, port in enumerate(ports, 2):
            if not isinstance(port, dict) or set(port) != {'role', 'address'} or not line(port.get('role')):
                issues.append(f'J{i} 需要 role 与 address 两项。')
                continue
            a = port['address']
            modules.append(f"J{i} · {port['role']}")
            if not isinstance(a, str) or not re.fullmatch('0[xX][0-9a-fA-F]{2}', a) or not 8 <= int(a, 16) <= 119:
                issues.append(f'J{i} 请输入普通 7 位从机地址 0x08–0x77，不要填读写字节。')
            elif int(a, 16) in used:
                issues.append(f'地址冲突 {a}。请核实地址脚能否改址，或采用独立总线。')
            else:
                used.add(int(a, 16))
    if issues:
        return p
    try:
        calc = pulls(s['bus_khz'], pf, ext)
    except ValueError as e:
        issues.append(str(e))
        return p
    if calc['added_ohm']:
        modules.append('板载 SCL、SDA 上拉')
    cards = json.loads((ROOT / 'references/cards.json').read_text(encoding='utf-8'))
    by_id = {c['id']: c for c in cards}
    selected = ['i2c-rc', 'red-led']
    if 'STM32F103' in s['brief'].upper():
        selected.append('f103-host')
    p.update(status='DRAFT', assumptions=s['assumptions'], i2c=calc, led_typ_ma=round((3.3 - 1.7) / 820 * 1000, 2),
             cards = [by_id[k] for k in selected], parts = make_parts(s, calc))
    return p


def main():
    import argparse
    import sys
    ap = argparse.ArgumentParser(description='Check one low-voltage I2C/LED candidate, without generating CAD files.')
    ap.add_argument('input', type=Path)
    args = ap.parse_args()
    try:
        result = plan(json.loads(args.input.read_text(encoding='utf-8-sig')))
    except (OSError, ValueError) as exc:
        print(f'输入或资源错误：{exc}', file=sys.stderr)
        return 1
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if result['issues'] else 0

if __name__ == '__main__':
    raise SystemExit(main())
