#!/bin/bash
# commit.sh "message": commits everything as whoever made the last commit.
# The imported art goes to GitHub's large file store, which is free up to 10 GB and keeps every version. So art is left out unless ART=1 is set: do that at milestones.
cd "$(dirname "$0")/.."; export GIT_AUTHOR_NAME="$(git log -1 --format=%an)" GIT_AUTHOR_EMAIL="$(git log -1 --format=%ae)"; export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
if [ "$ART" = 1 ]; then git add -A 2>/dev/null; else git add -A -- . ':!Content/WC' 2>/dev/null; fi
git commit -q -m "$1" -m "Co-Authored-By: Claude Code <noreply@anthropic.com>"; git log --oneline | head -1
