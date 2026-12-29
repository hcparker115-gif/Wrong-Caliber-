#!/bin/bash
# commit.sh "message": commits everything as whoever made the last commit
cd "$(dirname "$0")/.."; export GIT_AUTHOR_NAME="$(git log -1 --format=%an)" GIT_AUTHOR_EMAIL="$(git log -1 --format=%ae)"; export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
git add -A 2>/dev/null; git commit -q -m "$1" -m "Co-Authored-By: Claude Code <noreply@anthropic.com>"; git log --oneline | head -1
