#!/usr/bin/env bash
# 校验日报数据、重建索引、提交并推送到 GitHub。
# 用法: bash scripts/publish.sh [提交说明]
# 推送方式:
#   - 若存在 .deploy/github-token(单行,GitHub 细粒度令牌),用 HTTPS + 令牌推送;
#   - 否则用 origin 的默认方式(你在自己 Mac 终端里运行时会走 SSH 密钥)。
set -euo pipefail
cd "$(dirname "$0")/.."

python3 scripts/build_manifest.py

git add -A data index.html scripts README.md .nojekyll .gitignore 2>/dev/null || git add -A
if git diff --cached --quiet; then
  echo "没有新变化,无需提交。"
else
  msg="${1:-日报更新 $(date +%Y-%m-%d)}"
  git -c user.name="${GIT_AUTHOR_NAME:-AI Daily Bot}" -c user.email="${GIT_AUTHOR_EMAIL:-bot@users.noreply.github.com}" \
    commit -q -m "$msg"
  echo "已提交: $msg"
fi

branch="$(git rev-parse --abbrev-ref HEAD)"
if [ -s .deploy/github-token ]; then
  token="$(tr -d '[:space:]' < .deploy/github-token)"
  repo="$(git remote get-url origin | sed -E 's#^git@github.com:#https://github.com/#; s#^https://[^@]*@#https://#')"
  git push -q "https://x-access-token:${token}@${repo#https://}" "HEAD:${branch}"
else
  git push -q origin "HEAD:${branch}"
fi
echo "已推送到 origin/${branch}"
