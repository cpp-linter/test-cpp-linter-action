## <img alt="⚠" width="24" align="top" src="https://cpp-linter.github.io/m/hw.png"> cpp-linter: 10 warnings, 1 file to format

<img alt="⚠" width="20" align="absmiddle" src="https://cpp-linter.github.io/m/w.png"> **clang-format** 21.1.8: 1 file needs formatting<br>
<img alt="⚠" width="20" align="absmiddle" src="https://cpp-linter.github.io/m/w.png"> **clang-tidy** 21.1.8: 10 warnings, 8 can be fixed for you

<details open><summary><b>clang-tidy</b>: 10 warnings</summary>

[**`src/inventory.cpp`**](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89)

| Line | Finding |
|--:|:--|
| [5](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R5) | [performance-unnecessary-value-param](https://clang.llvm.org/extra/clang-tidy/checks/performance/unnecessary-value-param.html)<br>the parameter 'item' is copied for each invocation but only used as a const reference; consider making it a const reference |
| [12](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R12) | [readability-braces-around-statements](https://clang.llvm.org/extra/clang-tidy/checks/readability/braces-around-statements.html)<br>statement should be inside braces |
| [17](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R17) | [misc-include-cleaner](https://clang.llvm.org/extra/clang-tidy/checks/misc/include-cleaner.html)<br>no header providing "std::string" is directly included |
| [17](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R17) | [readability-convert-member-functions-to-static](https://clang.llvm.org/extra/clang-tidy/checks/readability/convert-member-functions-to-static.html)<br>method 'report' can be made static |
| [17](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R17) | [misc-include-cleaner](https://clang.llvm.org/extra/clang-tidy/checks/misc/include-cleaner.html)<br>no header providing "std::vector" is directly included |
| [17](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R17) | [performance-unnecessary-value-param](https://clang.llvm.org/extra/clang-tidy/checks/performance/unnecessary-value-param.html)<br>the parameter 'names' is copied for each invocation but only used as a const reference; consider making it a const reference |
| [18](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R18) | [readability-redundant-string-init](https://clang.llvm.org/extra/clang-tidy/checks/readability/redundant-string-init.html)<br>redundant string initialization |
| [20](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R20) | [readability-braces-around-statements](https://clang.llvm.org/extra/clang-tidy/checks/readability/braces-around-statements.html)<br>statement should be inside braces |
| [26](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R26) | [misc-use-internal-linkage](https://clang.llvm.org/extra/clang-tidy/checks/misc/use-internal-linkage.html)<br>function 'copy\_label' can be made static or moved into an anonymous namespace to enforce internal linkage |
| [29](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R29) | [clang-analyzer-security.insecureAPI.strcpy](https://clang.llvm.org/extra/clang-tidy/checks/clang-analyzer/security.insecureAPI.strcpy.html)<br>Call to function 'strcpy' is insecure as it does not provide bounding of the memory buffer. Replace unbounded copy functions with analogous functions that support length arguments such as 'strlcpy'. CWE-119 |

</details>

<details><summary><b>clang-format</b>: 1 file</summary>

- [`src/inventory.cpp`](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89), lines [2-3](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R2), [5-6](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R5), [13](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R13), [17](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R17), [19-20](https://github.com/cpp-linter/test-cpp-linter-action/pull/91/files#diff-86692e2d839ed594e419bf051dfd33cc4e4f5320ba085b189746a53dd2fede89R19)

</details>

<details><summary><b>How to fix</b></summary>

From the repository root, format the listed lines with clang-format 21:

```bash
clang-format -i --style=file --lines=2:3 --lines=5:6 --lines=13:13 --lines=17:17 --lines=19:20 src/inventory.cpp
```

Or let cpp-linter commit every fix: set `auto-fix: true`.

For the clang-tidy findings, give this to your coding agent:

```text
Fix these clang-tidy findings:
- src/inventory.cpp:5:26: the parameter 'item' is copied ... [performance-unnecessary-value-param]
- (the other 9 findings)
```

</details>

<sub>Powered by [**cpp-linter**](https://cpp-linter.github.io) | [Feedback](https://github.com/cpp-linter/cpp-linter-action/issues)</sub>
