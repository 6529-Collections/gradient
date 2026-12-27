# Contributing and reporting

You can report an error in the public record by [opening an issue](https://github.com/6529-Collections/6529-gradient/issues)
or sending a focused pull request. Include the affected ID or contract call, chain,
block number and hash, transaction or file, expected result and observation.
Describe any RPC or gateway limitations. An unavailable endpoint alone cannot
establish a change in the contract or a missing artwork.

For a sensitive concern, contact a repository maintainer privately before
sharing details. Keep provider keys, signing material and raw logs out of
reports, issues and commits.

Preserve the original contract and collection files. Investigate mismatches
against the [original release](https://github.com/6529-Collections/6529-gradient/tree/ca1ede60dd799bc17c14a4abcdc867fb6914dcb9)
or [Ethereum record](verification.md) before changing a snapshot. Run
formatting only on `test`. Sign off commits with `git commit -s` and include
the affected rule and [checks](testing.md) in the pull request.

## Check the writing

From the repository root, run [6529 Writer 0.10.2](https://github.com/6529-Collections/6529-writer/tree/v0.10.2)
with Python 3.10 or later and Git. The install command pins the same release
commit as the workflow.

```sh
python -m pip install "git+https://github.com/6529-Collections/6529-writer@c4367d585cea663be630b97356a8654455a3b3ab"
6529-writer check
```

[The pull request workflow](../.github/workflows/writing.yml) checks every
Markdown file. Strict findings fail the check. Review advisory findings in
context and preserve artwork titles exactly. See the [voice assignments](../.6529-writer.json).
Run `6529-writer guide --voice technical` for the default guide.
