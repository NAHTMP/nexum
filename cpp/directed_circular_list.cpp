#include <cstddef>
#include <iostream>
#include <string>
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
    std::string attachment;

    explicit Node(int nodeValue) : value(nodeValue) {}
};

class DirectedCircularList {
private:
    std::vector<Node*> nodes_;
    Node* head_ = nullptr;
    Node* tail_ = nullptr;
    Node* current_ = nullptr;

    void clearEdges() {
        for (Node* node : nodes_) {
            delete node->auxiliary;
            node->auxiliary = nullptr;
            node->direct = nullptr;
        }
    }

    void relink() {
        clearEdges();
        const std::size_t count = nodes_.size();

        if (count == 2) {
            nodes_[0]->auxiliary = new AuxiliaryNode(nodes_[1]);
            nodes_[1]->direct = nodes_[0];
        } else if (count >= 3) {
            for (std::size_t index = 0; index < count; ++index) {
                Node* node = nodes_[index];
                node->direct = nodes_[(index + count - 1) % count];
                node->auxiliary =
                    new AuxiliaryNode(nodes_[(index + 1) % count]);
            }
        }

        head_ = count == 0 ? nullptr : nodes_.front();
        tail_ = count == 0 ? nullptr : nodes_.back();
        if (current_ == nullptr && head_ != nullptr) {
            current_ = head_;
        }
    }

    static void printNode(const Node* node, std::ostream& output) {
        output << node->value;
        if (!node->attachment.empty()) {
            output << " [" << node->attachment << "]";
        }
    }

public:
    DirectedCircularList() = default;

    ~DirectedCircularList() {
        clearEdges();
        for (Node* node : nodes_) {
            delete node;
        }
    }

    DirectedCircularList(const DirectedCircularList&) = delete;
    DirectedCircularList& operator=(const DirectedCircularList&) = delete;

    std::size_t size() const {
        return nodes_.size();
    }

    bool empty() const {
        return nodes_.empty();
    }

    Node* head() const {
        return head_;
    }

    Node* tail() const {
        return tail_;
    }

    Node* current() const {
        return current_;
    }

    void add(int value) {
        nodes_.push_back(new Node(value));
        relink();
    }

    void append(int value) {
        add(value);
    }

    Node* find(int value) const {
        for (Node* node : nodes_) {
            if (node->value == value) {
                return node;
            }
        }
        return nullptr;
    }

    bool contains(int value) const {
        return find(value) != nullptr;
    }

    bool remove(Node* target) {
        std::size_t index = 0;
        while (index < nodes_.size() && nodes_[index] != target) {
            ++index;
        }
        if (index == nodes_.size()) {
            return false;
        }

        const bool removingCurrent = current_ == target;
        nodes_.erase(nodes_.begin() + static_cast<std::ptrdiff_t>(index));
        delete target->auxiliary;
        target->auxiliary = nullptr;
        target->direct = nullptr;
        delete target;

        if (removingCurrent) {
            current_ = nodes_.empty()
                           ? nullptr
                           : nodes_[index % nodes_.size()];
        }
        relink();
        return true;
    }

    bool removeValue(int value) {
        Node* target = find(value);
        return target != nullptr && remove(target);
    }

    Node* moveForward() {
        if (current_ == nullptr || current_->auxiliary == nullptr) {
            return nullptr;
        }
        current_ = current_->auxiliary->target;
        return current_;
    }

    Node* moveBackward() {
        if (current_ == nullptr || current_->direct == nullptr) {
            return nullptr;
        }
        current_ = current_->direct;
        return current_;
    }

    bool setPointer(int value, const std::string& description) {
        Node* node = find(value);
        if (node == nullptr) {
            return false;
        }
        node->attachment = description;
        return true;
    }

    std::string getPointer(int value) const {
        Node* node = find(value);
        return node == nullptr ? std::string() : node->attachment;
    }

    bool removePointer(int value) {
        Node* node = find(value);
        if (node == nullptr) {
            return false;
        }
        node->attachment.clear();
        return true;
    }

    bool pop(int& value) {
        if (tail_ == nullptr) {
            return false;
        }
        value = tail_->value;
        return remove(tail_);
    }

    bool dequeue(int& value) {
        if (head_ == nullptr) {
            return false;
        }
        value = head_->value;
        return remove(head_);
    }

    void push(int value) {
        append(value);
    }

    void enqueue(int value) {
        append(value);
    }

    void traverseForward(std::ostream& output = std::cout) const {
        if (empty()) {
            output << "List is empty\n";
            return;
        }

        Node* node = head_;
        for (std::size_t step = 0; step < nodes_.size(); ++step) {
            printNode(node, output);
            if (step + 1 == nodes_.size()) {
                output << '\n';
            } else {
                output << " -> ";
            }
            node = node->auxiliary == nullptr ? nullptr : node->auxiliary->target;
            if (node == nullptr && step + 1 < nodes_.size()) {
                output << "Broken auxiliary path\n";
                return;
            }
        }
    }

    void traverseBackward(std::ostream& output = std::cout) const {
        if (empty()) {
            output << "List is empty\n";
            return;
        }

        Node* node = tail_;
        for (std::size_t step = 0; step < nodes_.size(); ++step) {
            printNode(node, output);
            if (step + 1 == nodes_.size()) {
                output << '\n';
            } else {
                output << " -> ";
            }
            node = node->direct;
            if (node == nullptr && step + 1 < nodes_.size()) {
                output << "Broken direct path\n";
                return;
            }
        }
    }

    void printEdges(std::ostream& output = std::cout) const {
        for (Node* node : nodes_) {
            if (node->direct != nullptr) {
                output << node->value << " -> " << node->direct->value
                       << " (direct)\n";
            }
            if (node->auxiliary != nullptr) {
                output << node->value << " -> auxiliary -> "
                       << node->auxiliary->target->value << '\n';
            }
        }
    }
};

int main() {
    DirectedCircularList list;
    list.append(10);
    list.append(20);
    list.append(30);
    list.append(40);

    list.setPointer(10, "Tree A");
    list.setPointer(30, "External cycle");
    std::cout << "Forward traversal: ";
    list.traverseForward();
    std::cout << "Backward traversal: ";
    list.traverseBackward();
    std::cout << "Structural edges:\n";
    list.printEdges();

    Node* selected = list.find(20);
    if (selected != nullptr) {
        list.remove(selected);
    }
    std::cout << "After removing the node with value 20: ";
    list.traverseForward();

    Node* moved = list.moveForward();
    if (moved != nullptr) {
        std::cout << "Cursor moved forward to " << moved->value << '\n';
    }
    moved = list.moveBackward();
    if (moved != nullptr) {
        std::cout << "Cursor moved backward to " << moved->value << '\n';
    }

    DirectedCircularList taskQueue;
    taskQueue.enqueue(101);
    taskQueue.enqueue(102);
    taskQueue.enqueue(103);
    int task = 0;
    if (taskQueue.dequeue(task)) {
        std::cout << "Dequeued task " << task << '\n';
    }

    DirectedCircularList undoStack;
    undoStack.push(201);
    undoStack.push(202);
    int undoValue = 0;
    if (undoStack.pop(undoValue)) {
        std::cout << "Popped stack value " << undoValue << '\n';
    }
    return 0;
}
