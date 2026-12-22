#!/usr/bin/env python3
"""Split Duet's batch output into one file per article in src/articles/.

    python3 tools/split_articles.py duet-output.md [more-output.md ...]

Articles are separated by a line '=== NEXT ARTICLE ==='. Each must start with the front matter
from docs/ARTICLE-PROMPT.md (title, description, date, slug, tags). Existing files are not overwritten.
"""
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "articles"


def main(paths):
    text = "\n".join(Path(p).read_text() for p in paths)
    text = re.sub(r"^\s*NEXT TOPIC:.*$", "", text, flags=re.M)
    saved = skipped = 0
    for chunk in re.split(r"^\s*=== NEXT ARTICLE ===\s*$", text, flags=re.M):
        chunk = chunk.strip().strip("`").strip()
        if chunk.startswith("markdown\n"):
            chunk = chunk[len("markdown\n"):]
        m = re.match(r"---\n(.*?)\n---\n", chunk, re.S)
        if not m:
            if chunk:
                print("! skipped a part with no front matter:", chunk[:60].replace("\n", " "))
            continue
        slug = re.search(r'^slug:\s*"?([a-z0-9-]+)"?', m.group(1), re.M)
        if not slug:
            print("! skipped an article with no slug")
            continue
        dest = OUT / f"{slug.group(1)}.md"
        if dest.exists():
            print("= already exists, kept:", dest.name)
            skipped += 1
            continue
        dest.write_text(chunk + "\n")
        print("+ saved", dest.name)
        saved += 1
    print(f"{saved} saved, {skipped} already there. Next: python3 build.py")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
