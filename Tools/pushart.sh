#!/bin/bash
# Commits the imported art and sends everything to GitHub. Slow the first time.
cd "$(dirname "$0")/.."; ART=1 bash Tools/commit.sh "${1:-Art up to date}"; echo "files in the store: $(git lfs ls-files | wc -l)"
for i in 1 2 3 4 5; do GIT_TERMINAL_PROMPT=0 nice -n 15 git push origin moving-city:main 2>&1 | tr '\r' '\n' | tail -4; [ "$(git rev-parse HEAD)" = "$(git ls-remote origin main | cut -f1)" ] && { echo "GITHUB HAS IT"; exit 0; }; sleep 20; done; echo "PUSH FAILED"; exit 1
