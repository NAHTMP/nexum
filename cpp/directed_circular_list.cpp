#include <cstddef>
#include <iostream>
#include <vector>

struct Node;

struct AuxiliaryNode {
    Node* target = nullptr;
    explicit AuxiliaryNode(Node* node) : target(node) {}
};

struct Node {
    int value;
    Node* direct = nullptr;
    AuxiliaryNode* auxiliary = nullptr;
    explicit Node(int nodeValue) : value(nodeValue) {}
};

class DirectedCircularList {
private:
    std::vector<Node*> nodes_;
    Node* head_ = nullptr;
    Node* tail_ = nullptr;
    Node* current_ = nullptr;

public:
    ~DirectedCircularList() {
        for (Node* node : nodes_) {
            delete node->auxiliary;
            delete node;
        }
    }

    DirectedCircularList(const DirectedCircularList&) = delete;
    DirectedCircularList& operator=(const DirectedCircularList&) = delete;

    void relink() {
        for (Node* node : nodes_) {
            delete node->auxiliary;
            node->auxiliary = nullptr;
            node->direct = nullptr;
        }
        const std::size_t count = nodes_.size();
        if (count == 2) {
            nodes_[0]->auxiliary = new AuxiliaryNode(nodes_[1]);
            nodes_[1]->direct = nodes_[0];
        } else if (count >= 3) {
            for (std::size_t i = 0; i < count; ++i) {
                nodes_[i]->direct = nodes_[(i + count - 1) % count];
                nodes_[i]->auxiliary = new AuxiliaryNode(nodes_[ (i + 1) % count]);
            }
        }
        head_ = count ? nodes_.front() : nullptr;
        tail_ = count ? nodes_.back() : nullptr;
        if (current_ == nullptr && count) current_ = head_;
    }

    void add(int value) {
        nodes_.push_back(new Node(value));
        relink();
    }

    bool remove(Node* node) {
        for (std::size_t i = 0; i < nodes_.size(); ++i) {
            if (nodes_[i] != node) continue;
            nodes_.erase(nodes_.begin() + i);
            delete node->auxiliary;
            delete node;
            if (current_ == node) {
                current_ = nodes_.empty() ? nullptr : nodes_[i % nodes_.size()];
            }
            relink();
            return true;
        }
        return false;
    }

    Node* head() const { return head_; }
};

int main() {
    DirectedCircularList list;
    list.add(10);
    list.add(20);
    list.add(30);
    std::cout << "Directed circular list with auxiliary nodes\n";
    return 0;
}
