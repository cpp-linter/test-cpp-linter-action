# Mock: PR review (summary + 3 inline comments)

In a real review the `suggestion` blocks render as "Suggested change" diffs; here they show as code.

---

### Review summary

<img alt="⚠" width="20" align="absmiddle" src="https://cpp-linter.github.io/m/w.png"> **cpp-linter** suggests 9 changes (clang-format 21.1.8, clang-tidy 21.1.8)

---

### Inline, `src/inventory.cpp` lines 2-3 (one comment instead of two; keeps `<cstdlib>`)

<img alt="⚠" width="20" align="absmiddle" src="https://cpp-linter.github.io/m/w.png"> **Warning**: [misc-include-cleaner](https://clang.llvm.org/extra/clang-tidy/checks/misc/include-cleaner.html)

no header providing "std::string" is directly included

```suggestion
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
```
<sub>Also sorts the includes (clang-format)</sub>

---

### Inline, `src/inventory.cpp` lines 17-20 (findings first, then one change)

<img alt="⚠" width="20" align="absmiddle" src="https://cpp-linter.github.io/m/w.png"> **5 warnings**

- [readability-convert-member-functions-to-static](https://clang.llvm.org/extra/clang-tidy/checks/readability/convert-member-functions-to-static.html): method 'report' can be made static
- [performance-unnecessary-value-param](https://clang.llvm.org/extra/clang-tidy/checks/performance/unnecessary-value-param.html): the parameter 'names' is copied for each invocation but only used as a const reference
- [readability-redundant-string-init](https://clang.llvm.org/extra/clang-tidy/checks/readability/redundant-string-init.html): redundant string initialization
- [readability-braces-around-statements](https://clang.llvm.org/extra/clang-tidy/checks/readability/braces-around-statements.html): statement should be inside braces
- [misc-include-cleaner](https://clang.llvm.org/extra/clang-tidy/checks/misc/include-cleaner.html): no header providing "std::vector" is directly included (not fixed below)

```suggestion
std::string Inventory::report(const std::vector<std::string>& names)
{
    std::string out;
    for (const auto& name : names) {
        if (name.empty()) {
            continue;
        }
```

---

### Inline, formatting only (`src/inventory.cpp` line 13)

<img alt="⚠" width="20" align="absmiddle" src="https://cpp-linter.github.io/m/w.png"> **Formatting**: clang-format 21.1.8

```suggestion
        total += items_[index].quantity * items_[index].price;
```

