# Contributing to the 6529 Gradient Collection

Help collectors trace the collection using its public files. Start with one token and
explain what another reader can verify without a network connection.

## Contributing inference

Start with [`gradient-json/0`](gradient-json/0).

### Trace a Gradient from metadata to artwork

Compare token 0 with [the image numbered 000](gradient-image/000.png). Record the file
naming convention and what the metadata itself says. Test your mapping at a digit
boundary and look for format exceptions before extending it to the collection.

Create a small read-only inventory with one row per token. Separate missing files from
naming differences and references that require an external source. Keep the original
art, metadata and links intact.

You can give an AI agent this starting prompt.

> Check whether a token number leads a reader to the correct local artwork. Identify the
> relevant source and one counterexample to try. Give me a plan, the expected result and
> what remains unverified. Use only public material. Do not post, push or take any live
> action.

## Share your work

Check existing work for overlap and use one focused pull request. Include the revision,
a small example, how you checked it and any limits. For a larger effort, share one
result before asking people or agents to divide the rest. Review every suggestion
yourself. Sign off your own commits under the [Developer Certificate of
Origin](https://developercertificate.org/). Keep private data and security concerns out
of public reports.
