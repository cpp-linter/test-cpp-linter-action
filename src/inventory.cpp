#include "inventory.hpp"
#include <string>
#include <vector>

void Inventory::add(const Item& item)
{
    items_.push_back(item);
}

double Inventory::total_value() const
{
    double total = 0;
    for (const auto& item : items_) {
        total += item.quantity * item.price;
    }
    return total;
}

std::string Inventory::report(const std::vector<std::string>& names)
{
    std::string out;
    for (const auto& name : names) {
        if (name.empty()) {
            continue;
        }
        out += name + "\n";
    }
    return out;
}
