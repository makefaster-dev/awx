"""Inject a static boot splash into the built UI index page.

The built SPA ships an empty <body> and paints nothing until the entire
JS boot chain has loaded, leaving users on a blank white screen. This
packaging step inlines a small static shell (plus a script that removes
it as soon as the app mounts) so the first paint shows branded content
immediately. Run by the ui Makefile after the UI build is copied.
"""

import sys


def main(index_path, splash_path):
    with open(splash_path) as f:
        splash = f.read().strip()
    with open(index_path) as f:
        html = f.read()
    if 'awx-boot-splash' in html:
        print(f"SKIP: boot splash already present in {index_path}")
        return
    if '<body>' not in html:
        raise SystemExit(f"ERROR: no <body> tag found in {index_path}")
    html = html.replace('<body>', '<body>' + splash, 1)
    with open(index_path, 'w') as f:
        f.write(html)
    print(f"Injected boot splash into {index_path}")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
