#!/usr/bin/env bash
# Moves due commits from the `scheduled` branch onto main, oldest first.
# A commit is due when its message has "Publish-Date: YYYY-MM-DD" on or before today (New York time).
# Stops at the first commit that isn't due yet (or has no Publish-Date), so order is kept.
set -euo pipefail

# Runs hourly; a day's guide goes out on the first run at or after PUBLISH_HOUR (New York time).
if [ -z "${TODAY:-}" ]; then
  if [ "$(TZ=America/New_York date +%-H)" -ge "${PUBLISH_HOUR:-8}" ]; then
    today=$(TZ=America/New_York date +%F)
  else
    today=$(TZ=America/New_York date -d yesterday +%F)
  fi
else
  today="$TODAY"
fi
git fetch origin main scheduled 2>/dev/null || { echo "No scheduled branch, nothing to do."; exit 0; }
git checkout -q main
git reset -q --hard origin/main

published=0
for sha in $(git cherry origin/main origin/scheduled | awk '$1=="+"{print $2}'); do
  d=$(git log -1 --format=%B "$sha" | sed -n 's/^Publish-Date: *//p' | head -1)
  if [ -z "$d" ] || [[ "$d" > "$today" ]]; then
    echo "Next: $(git log -1 --format=%s "$sha") (${d:-no Publish-Date})"
    break
  fi
  echo "Publishing: $(git log -1 --format=%s "$sha") ($d)"
  git cherry-pick "$sha" >/dev/null
  published=$((published + 1))
done

if [ "$published" -eq 0 ]; then echo "Nothing due today ($today)."; exit 0; fi

# Queued pages may predate the light/dark toggle.
python3 .github/scripts/add-theme-toggle.py

# Queued pages were copied from an older page, so match the current CSS cache-busting versions.
for css in site.css guides.css; do
  v=$(grep -o "/$css?v=[0-9a-z]*" index.html guides/index.html | head -1 | sed 's/.*?v=//')
  [ -n "$v" ] && find . -name '*.html' -not -path './.git/*' -exec sed -i.bak "s#/$css?v=[0-9a-z]*#/$css?v=$v#g" {} + && find . -name '*.html.bak' -delete
done
if ! git diff --quiet; then git commit -qam "Sync CSS versions and theme toggle on newly published pages"; fi

git push -q origin main
echo "published=$published" >> "${GITHUB_OUTPUT:-/dev/null}"

# Drop the published commits from the queue.
git checkout -q -B scheduled origin/scheduled
if git rebase -q origin/main 2>/dev/null || git rebase -q main; then
  git push -q -f origin scheduled
else
  git rebase --abort; echo "Queue rebase had conflicts; left scheduled as is."
fi
git checkout -q main
