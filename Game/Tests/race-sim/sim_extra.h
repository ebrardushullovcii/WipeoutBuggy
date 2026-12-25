#pragma once
#include "unreal.h"
#include <set>
#include <sstream>
#include <iomanip>
#include <cmath>

template <class T> struct TSet : std::set<T> {
    void Add(const T& v) { this->insert(v); }
    bool Contains(const T& v) const { return this->find(v) != this->end(); }
    void Reset() { this->clear(); }
};
