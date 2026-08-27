"""Inline the UI entry loader script into the built index page.

The entry script is a small webpack loader whose only job is to request the
real chunk group, so serving it as a separate file costs one extra network
round trip at the head of every cold load. Inlining it at the end of <body>
keeps the same execution order (after parse, like defer) while removing that
hop. Skips itself if the script contains Django template delimiters, since
the index page is rendered through the template engine.

Run by the ui Makefile after the UI build is copied.
"""

import os
import re
import sys


def main(index_path):
    with open(index_path) as f:
        html = f.read()

    match = re.search(r'<script[^>]*\bsrc="[^"]*/((?:[^"/]+)\.js)"[^>]*></script>', html)
    if not match:
        print(f"SKIP: no external entry script tag found in {index_path}")
        return
    tag, script_name = match.group(0), match.group(1)
    script_path = os.path.join(os.path.dirname(index_path), script_name)
    with open(script_path) as f:
        js = f.read()

    if any(seq in js for seq in ('{{', '{%', '{#', '</script')):
        print(f"SKIP: {script_name} contains template or script delimiters; leaving it external")
        return

    html = html.replace(tag, '', 1)
    html = html.replace('</body>', f'<script>{js}</script></body>', 1)
    with open(index_path, 'w') as f:
        f.write(html)
    print(f"Inlined {script_name} into {index_path}")


if __name__ == '__main__':
    main(sys.argv[1])
