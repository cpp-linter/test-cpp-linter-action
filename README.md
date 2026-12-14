# test-cpp-linter-action

[![ci](https://img.shields.io/github/actions/workflow/status/cpp-linter/test-cpp-linter-action/cpp-lint-action.yml?branch=master&label=ci&labelColor=454a63)](https://github.com/cpp-linter/test-cpp-linter-action/actions/workflows/cpp-lint-action.yml)
[![part of cpp-linter](https://img.shields.io/badge/part%20of-cpp--linter-ffc20a?labelColor=454a63)](https://cpp-linter.github.io/)

The test repository of [cpp-linter-action](https://github.com/cpp-linter/cpp-linter-action). Its
workflows run the action on C++ code with known clang-format and clang-tidy problems, on Linux,
macOS and Windows, for every LLVM version the static binaries build.

[Website](https://cpp-linter.github.io/) ·
[cpp-linter-action](https://github.com/cpp-linter/cpp-linter-action) ·
[Discussions](https://github.com/orgs/cpp-linter/discussions)

Report problems with the action in [its issues](https://github.com/cpp-linter/cpp-linter-action/issues).

## End-to-end test on a real pull request

The [`e2e on a real PR`](https://github.com/cpp-linter/test-cpp-linter-action/actions/workflows/e2e-pr.yml)
workflow tests a branch, tag or commit of cpp-linter-action on a real pull request in this repository:

1. Start the workflow with "Run workflow" and enter the action ref (for example `main` or `v3.0.0-rc0`)
   and the clang version.
2. It creates a branch `e2e/run-<id>` with known lint problems and opens a PR for it.
3. The PR runs the action on Linux, macOS and Windows, then checks the thread comment, the PR
   review, the file annotations and the outputs, and posts the result as a PR comment.
4. If everything passed, the PR is closed and its branch deleted. If not, it stays open for a look.

GitHub does not start workflows for a PR that was opened with the default token. Until a
repository secret named `E2E_TOKEN` exists (a token that may push branches and open PRs here),
close and reopen the PR from step 2 to start the test.
