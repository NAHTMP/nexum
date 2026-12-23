#include <cstddef>
#include <iostream>
#include <queue>

struct TreeNode {
    int value;
    TreeNode* left = nullptr;
    TreeNode* right = nullptr;

    explicit TreeNode(int nodeValue) : value(nodeValue) {}
};

void insert(TreeNode*& root, int value) {
    if (root == nullptr) {
        root = new TreeNode(value);
        return;
    }

    TreeNode* current = root;
    while (true) {
        if (value == current->value) {
            return;
        }
        if (value < current->value) {
            if (current->left == nullptr) {
                current->left = new TreeNode(value);
                return;
            }
            current = current->left;
        } else {
            if (current->right == nullptr) {
                current->right = new TreeNode(value);
                return;
            }
            current = current->right;
        }
    }
}

bool contains(const TreeNode* root, int value) {
    const TreeNode* current = root;
    while (current != nullptr) {
        if (value == current->value) {
            return true;
        }
        current = value < current->value ? current->left : current->right;
    }
    return false;
}

void inorderTraversal(const TreeNode* node, std::ostream& output = std::cout) {
    if (node == nullptr) {
        return;
    }
    inorderTraversal(node->left, output);
    output << node->value << ' ';
    inorderTraversal(node->right, output);
}

void preorderTraversal(const TreeNode* node, std::ostream& output = std::cout) {
    if (node == nullptr) {
        return;
    }
    output << node->value << ' ';
    preorderTraversal(node->left, output);
    preorderTraversal(node->right, output);
}

void postorderTraversal(const TreeNode* node, std::ostream& output = std::cout) {
    if (node == nullptr) {
        return;
    }
    postorderTraversal(node->left, output);
    postorderTraversal(node->right, output);
    output << node->value << ' ';
}

void levelOrderTraversal(const TreeNode* root, std::ostream& output = std::cout) {
    if (root == nullptr) {
        return;
    }
    std::queue<const TreeNode*> pending;
    pending.push(root);
    while (!pending.empty()) {
        const TreeNode* node = pending.front();
        pending.pop();
        output << node->value << ' ';
        if (node->left != nullptr) {
            pending.push(node->left);
        }
        if (node->right != nullptr) {
            pending.push(node->right);
        }
    }
}

std::size_t nodeCount(const TreeNode* node) {
    if (node == nullptr) {
        return 0;
    }
    return 1 + nodeCount(node->left) + nodeCount(node->right);
}

int treeHeight(const TreeNode* node) {
    if (node == nullptr) {
        return 0;
    }
    const int leftHeight = treeHeight(node->left);
    const int rightHeight = treeHeight(node->right);
    return 1 + (leftHeight > rightHeight ? leftHeight : rightHeight);
}

const TreeNode* minimumNode(const TreeNode* node) {
    if (node == nullptr) {
        return nullptr;
    }
    while (node->left != nullptr) {
        node = node->left;
    }
    return node;
}

const TreeNode* maximumNode(const TreeNode* node) {
    if (node == nullptr) {
        return nullptr;
    }
    while (node->right != nullptr) {
        node = node->right;
    }
    return node;
}

void destroyTree(TreeNode* node) {
    if (node == nullptr) {
        return;
    }
    destroyTree(node->left);
    destroyTree(node->right);
    delete node;
}

int main() {
    TreeNode* root = nullptr;
    const int values[] = {12, 6, 18, 3, 9, 15, 21, 8, 10};
    for (int value : values) {
        insert(root, value);
    }

    std::cout << "In-order traversal: ";
    inorderTraversal(root);
    std::cout << "\nPre-order traversal: ";
    preorderTraversal(root);
    std::cout << "\nPost-order traversal: ";
    postorderTraversal(root);
    std::cout << "\nLevel-order traversal: ";
    levelOrderTraversal(root);
    std::cout << "\nNode count: " << nodeCount(root) << '\n';
    std::cout << "Tree height: " << treeHeight(root) << '\n';
    std::cout << "Contains 15: " << (contains(root, 15) ? "yes" : "no") << '\n';

    const TreeNode* minimum = minimumNode(root);
    const TreeNode* maximum = maximumNode(root);
    if (minimum != nullptr && maximum != nullptr) {
        std::cout << "Minimum: " << minimum->value
                  << ", maximum: " << maximum->value << '\n';
    }

    destroyTree(root);
    return 0;
}
