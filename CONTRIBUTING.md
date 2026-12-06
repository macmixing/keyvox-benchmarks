# KeyVox Benchmarks Contribution Guide

The guidelines below document the process for contributing to this repository. Please read the whole thing.

## Goals

These benchmarks are only useful if anyone can check them. Contributions I'd especially appreciate:

- Reproducing a run on your own device and reporting what you got.
- Pointing out a flaw in the method, the scoring, or how a result is reported.
- Finding a result in the archive that doesn't match the report.
- Improving docs, scripts, and reproduction steps.

## Issues

- Please check existing issues (even closed ones) before opening a new issue.
- For a problem with a published result, include:
  - The benchmark and the number in question.
  - The archive file and record, if it concerns specific results.
  - What you expected and what you found.
- For a reproduction, include:
  - The device, OS version, and keyboard versions you tested.
  - The commit of this repository you ran.
  - The commands you ran and their output, such as the benchmark's score check.
- Remove device IDs, signing details, and any other private values from logs before posting them.

## Pull Requests

### Getting Started

- Please don't open a pull request if you don't plan to see it through.
- Adhere to the existing code style.
- One logical change per PR.
- Avoid unrelated refactors.
- Never edit archived results by hand. Archives change only by rerunning the documented scripts.
- A change to scoring must keep the benchmark's score check reproducing its archived results, or explain in the PR why the published numbers should change.
- Keep all docs up to date with your changes.
- AI assisted coding is MORE than fine, but keep the codebase clean.
- Do the pull request from a new branch. Never the default branch (`main`).

### Submission

- Give the pull request a clear title and description. It's your time to let everyone know why this change matters.
- Make sure the "Allow edits from maintainers" checkbox is checked. This will help pull requests move along quicker and be merged sooner.
- Make sure to reference any issues your pull request fixes (e.g. `Fixes #123`).

### Review

- Please push new commits when doing changes to the pull request. Remaining commits will be squashed when merging.
- Be patient with reviews. I'm one person at the moment, but would love help. So if that's you, reach out!
- Thank you for your contribution!
