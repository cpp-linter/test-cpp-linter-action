// Deliberate bugs, one for each way that clang-tidy can find them.

// clang-diagnostic-return-stack-address (a compiler warning)
int* dangling()
{
    int local = 1;
    return &local;
}

// clang-analyzer-core.NullDereference
int null_dereference()
{
    int* pointer = nullptr;
    return *pointer;
}

// bugprone-integer-division
double half(int value)
{
    return value / 2;
}
