# Contributing

The rules for a board directory are in [the board contract](docs/board-contract.md). In short:

- every board answers the same commands (`deps`, `info`, `all`, `flash`, `--dry-run`), pins every source
  and download, and documents each step in numbered chapters with diagrams;
- scripts pass `shellcheck -x` and complete in `--dry-run` on Ubuntu 24.04;
- diagrams are generated (`tools/diagrams.sh`), never edited by hand, and CI fails when a committed
  SVG differs from its generator;
- say in the board's status table exactly what was verified, and how. Never claim a hardware boot that
  was not performed.

## Before you push

```bash
tools/diagrams.sh                       # regenerate the SVGs
python3 tools/check-links.py            # every relative link resolves
pip install -r requirements-docs.txt    # once
python3 tools/build-site.py --strict    # builds the documentation site; any warning fails
python3 tools/build-site.py --serve     # or preview it at http://127.0.0.1:8000
```

Each board's own checks (from inside its directory): `shellcheck -x build.sh scripts/*.sh scripts/lib/*.sh`
and `./build.sh --dry-run all`.

Two more checks run in CI and are quick to run first:

```bash
python3 tools/course.py                 # course.yml lists every numbered chapter
python3 tools/check-names.py            # no retired names or personal e-mail addresses
```

## Adding a chapter

Add the file with the next number, then add it to its module in [course.yml](course.yml), the reading order
that the Kokeb Labs learning hub publishes. CI fails if a numbered chapter is missing from it. The lesson's
title comes from its first heading, so write it there only.

## The documentation site

`tools/build-site.py` gathers `docs/`, each board's `README.md` and `docs/`, and the landing page in
`site/`, rewrites the relative links, generates the navigation and runs MkDocs (configuration in
`mkdocs.yml`). A push to `main` that touches documentation publishes it to GitHub Pages with
`.github/workflows/pages.yml`.

Write documentation as ordinary Markdown next to the code, with relative links; the site build turns
links to files that are not pages (scripts, configs) into links to the file on GitHub.

## Branches, commits and pull requests

- Branch from `main` with a prefix that says what the change is: `feat/`, `fix/`, `docs/`, `ci/` or `chore/`.
- Pull requests are squash-merged, so the pull request's title becomes the commit on `main`: write it as a short,
  plain sentence of what changes.
- Commits carry their author's name and the GitHub no-reply e-mail address, and nothing else: no
  `Co-Authored-By`, `Signed-off-by` or tool and bot attribution lines.
- Fill in the pull request template, including which boards the change was run on.

## Licence of contributions

The text and diagrams are under [CC BY 4.0](LICENSE-docs) and the code under the [MIT licence](LICENSE). By
contributing you agree that your contribution is licensed the same way. A file that names its own licence (an
SPDX line), and a patch under a board's `patches/` directory, keeps the licence of the project it comes from.

Report security problems privately, as [SECURITY.md](.github/SECURITY.md) says, not in an issue.
