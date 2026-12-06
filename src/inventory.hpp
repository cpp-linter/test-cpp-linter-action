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
    void add(const Item& item);
    double total_value() const;
    static std::string report(const std::vector<std::string>& names);

private:
    std::vector<Item> items_;
};
