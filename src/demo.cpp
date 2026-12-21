/** This is a very ugly test code (doomed to fail linting) */
#include "demo.hpp"
#include <cstdio>
#include <cstddef>

// using size_t from cstddef
size_t dummyFunc(size_t i) { return i; }

int main()
{
    for (;;) {
        puts("A from the pull request");
        break;
    }

    int total = 0;
    for (int i = 0; i < 3; ++i) {
        total += i;
    }
    if (total == 3) {
        puts("B from the pull request");
    }

    return 0;
}
