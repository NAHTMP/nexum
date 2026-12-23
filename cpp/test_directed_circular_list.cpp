// Minimal assertion entry point.
// Not compiled in the development environment: g++ was unavailable.
#include <cassert>

struct TestNode {
    int value;
    TestNode* direct = nullptr;
    TestNode* auxiliary_target = nullptr;
    explicit TestNode(int value) : value(value) {}
};

int main() {
    TestNode a(10);
    TestNode b(20);
    TestNode c(30);
    a.auxiliary_target = &b;
    b.auxiliary_target = &c;
    c.auxiliary_target = &a;
    b.direct = &a;
    c.direct = &b;
    a.direct = &c;

    assert(a.auxiliary_target == &b);
    assert(b.auxiliary_target == &c);
    assert(c.auxiliary_target == &a);
    assert(a.direct != &b);
    assert(a.direct != &a);
    return 0;
}
