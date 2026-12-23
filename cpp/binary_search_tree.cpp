#include <iostream>
#include <unordered_set>
#include <vector>

struct TreeNode {
    int value;
    TreeNode* left = nullptr;
    TreeNode* right = nullptr;
    explicit TreeNode(int value) : value(value) {}
};

void insert(TreeNode*& root, int value) {
    if (!root) {
        root = new TreeNode(value);
        return;
    }
    if (value < root->value) insert(root->left, value);
    else if (value > root->value) insert(root->right, value);
}
