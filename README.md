# Advent Of Code

Python based solutions to the annual Advent of Code challenge, with
scaffolding heavily supplied by
[advent-of-code-data](https://github.com/wimglenn/advent-of-code-data).

<!-- aoc-badges:start -->
<!-- aoc-badges:end -->

Stars are only counted for parts the code in this repo reproduces
correctly on every run (see [ci/README.md](ci/README.md)).

## Timings

<!-- aoc-timings:start -->
_Populated automatically by the "Advent of Code progress" workflow._
<!-- aoc-timings:end -->

## Setup

1. Install this package using `pip install -e .`

2. [Configure aocd](https://github.com/wimglenn/advent-of-code-data#quickstart)
pylint:
```
pylint ./aoc_cqkh42 --load-plugins=pylint.extensions.mccabe

```
read more about other pylint extensions


need to add coverage to pre-commit
check for complexity in pre-commit

# TODO do I need to abstract out binary search?
# TODO how many places can we use more_itertools
# todo make parse data an internal function
