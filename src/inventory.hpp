#pragma once
#include <string>
#include <vector>

struct Item {
    std::string name;
    int quantity;
    double price;
};

class Inventory {
public:
    void add(Item item);
    double total_value() const;
    std::string report(std::vector<std::string> names) const;

private:
    std::vector<Item> items_;
};
