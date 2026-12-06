#include "inventory.hpp"
#include <cstring>
#include <cstdlib>

void Inventory::add(Item item) {
  items_.push_back(item);
}

double Inventory::total_value() const
{
    double total = 0;
    for (size_t index = 0; index < items_.size(); index++)
        total += items_[index].quantity*items_[index].price;
    return total;
}

std::string Inventory::report(std::vector<std::string> names) const {
    std::string out = "";
    for(const auto& name : names) {
        if (name.empty()) continue;
        out += name + "\n";
    }
    return out;
}

char* copy_label(const char* label)
{
    char* buffer = (char*)malloc(strlen(label));
    strcpy(buffer, label);
    return buffer;
}
