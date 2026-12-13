# Security policy

Report a vulnerability privately through a GitHub security advisory on this repository
(**Security** > **Advisories** > **Report a vulnerability**), never in a public issue or pull request.

What counts here: a build script that could harm the machine it runs on or the board it flashes, a pinned download
that is not what it claims to be, or advice in the documentation that leaves a board open (for example a default
password that does not say it must be changed). The Kokeb Labs policy, scope and response times are in the
organisation's [SECURITY.md](https://github.com/kokeb-labs/.github/blob/main/SECURITY.md).

The software the scripts download (U-Boot, TF-A, OP-TEE, Linux, Debian, Alpine, vendor firmware) is not part of this
repository: report problems in it to its own project.
