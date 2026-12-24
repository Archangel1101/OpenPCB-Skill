"""Create an offline design record without touching an existing file."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def start(folder, name, brief):
    if any(not x.strip() or not x.isprintable() for x in [name, brief]):
        raise ValueError('项目名与需求都应为非空单行文字。')
    template = (ROOT / 'assets/design.md').read_text(encoding='utf-8')
    output = folder / 'design.md'
    folder.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8') as dest:
        dest.write(template.replace('{{REV}}', 'r01').replace('{{PROJECT}}', name)
                   .replace('{{BRIEF}}', brief))
    return output

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Create a PCB design record in a new or existing directory.')
    parser.add_argument('directory', type=Path)
    parser.add_argument('--name', required=True)
    parser.add_argument('--brief', required=True)
    args = parser.parse_args()
    try:
        print(start(args.directory, args.name, args.brief))
    except (OSError, ValueError) as error:
        parser.error(str(error))
