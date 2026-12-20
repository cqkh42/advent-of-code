#!/usr/bin/env bash
# Keep the aocd cache (inputs + answers) encrypted on the orphan `aoc-data`
# branch, so nothing from adventofcode.com is ever published in plaintext.
#
#   ci/cache.sh restore          # CI: decrypt branch -> $AOCD_DIR
#   ci/cache.sh save             # CI: encrypt $AOCD_DIR -> branch (if changed)
#   ci/cache.sh seed <user_id>   # local, once: upload your ~/.config/aocd
#
# Needs AOC_CACHE_PASSPHRASE in the environment.
set -euo pipefail

BRANCH=aoc-data
BLOB=aocd-cache.tar.gz.gpg
AOCD_DIR=${AOCD_DIR:-$HOME/.config/aocd}
: "${AOC_CACHE_PASSPHRASE:?set AOC_CACHE_PASSPHRASE}"

encrypt() { gpg --batch --yes --quiet --symmetric --cipher-algo AES256 \
                --passphrase-fd 3 -o "$1" 3<<<"$AOC_CACHE_PASSPHRASE"; }
decrypt() { gpg --batch --quiet --decrypt --passphrase-fd 3 "$1" \
                3<<<"$AOC_CACHE_PASSPHRASE"; }

# Only the user's own data dir + user_id: never tokens.json / token2id.json.
pack() {
  local user_id
  user_id=$(cat "$AOCD_DIR/user_id")
  tar -C "$AOCD_DIR" --sort=name --mtime='2000-01-01' --owner=0 --group=0 \
      -czf - user_id "$user_id" | encrypt "$1"
}

push_blob() {
  local blob=$1 work
  work=$(mktemp -d)
  git -C "$work" init -q
  git -C "$work" checkout -q --orphan "$BRANCH"
  cp "$blob" "$work/$BLOB"
  printf 'Encrypted aocd cache used by .github/workflows/aoc.yml. Do not edit.\n' \
    > "$work/README.md"
  git -C "$work" add .
  git -C "$work" -c user.name="${GIT_AUTHOR_NAME:-aoc-bot}" \
      -c user.email="${GIT_AUTHOR_EMAIL:-aoc-bot@users.noreply.github.com}" \
      commit -q -m "Update encrypted aocd cache"
  # single commit, force-pushed: no history of old blobs piles up.
  # Pushed from the main checkout so it uses that checkout's credentials.
  git fetch -q "$work" "$BRANCH"
  git push -q -f origin "FETCH_HEAD:refs/heads/$BRANCH"
  rm -rf "$work"
}

case "${1:-}" in
  restore)
    mkdir -p "$AOCD_DIR"
    if git fetch -q --depth=1 origin "$BRANCH" 2>/dev/null; then
      git show "FETCH_HEAD:$BLOB" > /tmp/cache.gpg
      decrypt /tmp/cache.gpg | tar -C "$AOCD_DIR" -xzf -
      # fingerprint of the contents, so `save` can tell if anything changed
      (cd "$AOCD_DIR" && find . -type f -print0 | sort -z | xargs -0 sha256sum) \
        | sha256sum > /tmp/cache.sum
      echo "restored cache for user $(cat "$AOCD_DIR/user_id")"
    else
      echo "no $BRANCH branch yet: seed it with 'ci/cache.sh seed'" >&2
      exit 1
    fi
    ;;
  save)
    now=$(cd "$AOCD_DIR" && find . -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum)
    if [[ -f /tmp/cache.sum && "$now" == "$(cat /tmp/cache.sum)" ]]; then
      echo "cache unchanged"; exit 0
    fi
    pack /tmp/cache.gpg
    push_blob /tmp/cache.gpg
    echo "cache saved"
    ;;
  seed)
    user_id=${2:?usage: ci/cache.sh seed <aocd user id, see ~/.config/aocd/token2id.json>}
    [[ -d "$AOCD_DIR/$user_id" ]] || { echo "no $AOCD_DIR/$user_id" >&2; exit 1; }
    echo "$user_id" > "$AOCD_DIR/user_id"
    tmp=$(mktemp)
    pack "$tmp"
    push_blob "$tmp"
    rm -f "$tmp"
    echo "seeded $BRANCH from $AOCD_DIR/$user_id"
    ;;
  *) sed -n '2,10p' "$0"; exit 2 ;;
esac
