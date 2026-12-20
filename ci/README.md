# Progress and timings workflow

`.github/workflows/aoc.yml` runs every implemented solution against my real
puzzle inputs, checks the answers, and rewrites the star badges and timing
tables in the top-level README.

## How it avoids the usual problems

| Problem | What we do |
|---|---|
| Inputs/answers must not be published | The aocd cache is kept **only** as a GPG (AES-256) encrypted tarball on the orphan `aoc-data` branch. The passphrase is a repo secret. Session tokens are never stored in it. Bench results only record pass/fail and timings, never the answers. |
| Hammering adventofcode.com | `sync` works out locally what is missing and only asks for that: inputs for implemented days without one, and the puzzle page for parts whose answer isn't cached **and** whose source file changed since the last check. 3 s between requests and at most 40 per run; anything left waits for the next run. After the first seeding, a normal run makes 0–2 requests. |
| Network skewing timings | `sync` and `bench` are separate steps. `bench` is fully offline (each part runs in its own subprocess with networking pointed at a dead proxy). |
| Session token expires | The token is only used when there is something new to download, and it is validated with one request first. If it's dead, the run still benchmarks and updates the README from the cache, then **fails at the end**, so GitHub emails you. |

## One-time setup

1. Create two repository secrets (Settings → Secrets and variables → Actions):
   - `AOC_SESSION`: the `session` cookie from adventofcode.com
   - `AOC_CACHE_PASSPHRASE`: a long random string, e.g. `openssl rand -base64 32`

   ```sh
   gh secret set AOC_SESSION
   gh secret set AOC_CACHE_PASSPHRASE
   ```

2. Seed the encrypted cache from the aocd cache you already have locally, so
   CI never has to download years of inputs:

   ```sh
   cat ~/.config/aocd/token2id.json        # find your id, e.g. cqkh42.github.123456
   export AOC_CACHE_PASSPHRASE='<same as the secret>'
   ci/cache.sh seed cqkh42.github.123456
   ```

   Inputs or answers missing locally are fetched by CI, a few per run.

3. Run the workflow from the Actions tab, or push to `main`.

## When the token expires

The workflow goes red with "AoC session token is missing or expired". Log in to
adventofcode.com, copy the new `session` cookie and run `gh secret set AOC_SESSION`.
Nothing else needs doing: the cache is keyed on your aocd user id, not the token.

## Running locally

```sh
python ci/aoc_ci.py sync          # uses $AOC_SESSION, only if anything is missing
python ci/aoc_ci.py bench --years 2025
python ci/aoc_ci.py readme
```

Locally this uses `~/.config/aocd` (or `$AOCD_DIR`). It needs a `user_id`
file there, which `ci/cache.sh seed` writes.
