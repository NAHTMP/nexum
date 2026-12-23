import java.util.ArrayDeque;
import java.util.Queue;

public class BinarySearchTree {
    public static final class Node {
        public final int value;
        public Node left;
        public Node right;

        public Node(int value) {
            this.value = value;
        }
    }

    public static void insert(Node root, int value) {
        if (root == null) {
            throw new IllegalArgumentException("Use insertValue for an empty tree");
        }

        Node current = root;
        while (true) {
            if (value == current.value) {
                return;
            }
            if (value < current.value) {
                if (current.left == null) {
                    current.left = new Node(value);
                    return;
                }
                current = current.left;
            } else {
                if (current.right == null) {
                    current.right = new Node(value);
                    return;
                }
                current = current.right;
            }
        }
    }

    public static Node insertValue(Node root, int value) {
        if (root == null) {
            return new Node(value);
        }
        insert(root, value);
        return root;
    }

    public static boolean contains(Node root, int value) {
        Node current = root;
        while (current != null) {
            if (value == current.value) {
                return true;
            }
            current = value < current.value ? current.left : current.right;
        }
        return false;
    }

    public static void inorderTraversal(Node node) {
        inorderTraversal(node, System.out);
    }

    public static void inorderTraversal(Node node, java.io.PrintStream output) {
        if (node == null) {
            return;
        }
        inorderTraversal(node.left, output);
        output.print(node.value + " ");
        inorderTraversal(node.right, output);
    }

    public static void preorderTraversal(Node node) {
        preorderTraversal(node, System.out);
    }

    public static void preorderTraversal(Node node, java.io.PrintStream output) {
        if (node == null) {
            return;
        }
        output.print(node.value + " ");
        preorderTraversal(node.left, output);
        preorderTraversal(node.right, output);
    }

    public static void postorderTraversal(Node node) {
        postorderTraversal(node, System.out);
    }

    public static void postorderTraversal(Node node, java.io.PrintStream output) {
        if (node == null) {
            return;
        }
        postorderTraversal(node.left, output);
        postorderTraversal(node.right, output);
        output.print(node.value + " ");
    }

    public static void levelOrderTraversal(Node root) {
        levelOrderTraversal(root, System.out);
    }

    public static void levelOrderTraversal(Node root, java.io.PrintStream output) {
        if (root == null) {
            return;
        }
        Queue<Node> pending = new ArrayDeque<>();
        pending.add(root);
        while (!pending.isEmpty()) {
            Node node = pending.remove();
            output.print(node.value + " ");
            if (node.left != null) {
                pending.add(node.left);
            }
            if (node.right != null) {
                pending.add(node.right);
            }
        }
    }

    public static int nodeCount(Node node) {
        if (node == null) {
            return 0;
        }
        return 1 + nodeCount(node.left) + nodeCount(node.right);
    }

    public static int treeHeight(Node node) {
        if (node == null) {
            return 0;
        }
        return 1 + Math.max(treeHeight(node.left), treeHeight(node.right));
    }

    public static Node minimumNode(Node node) {
        if (node == null) {
            return null;
        }
        while (node.left != null) {
            node = node.left;
        }
        return node;
    }

    public static Node maximumNode(Node node) {
        if (node == null) {
            return null;
        }
        while (node.right != null) {
            node = node.right;
        }
        return node;
    }

    public static void main(String[] args) {
        Node root = null;
        int[] values = {12, 6, 18, 3, 9, 15, 21, 8, 10};
        for (int value : values) {
            root = insertValue(root, value);
        }

        System.out.print("In-order traversal: ");
        inorderTraversal(root);
        System.out.print("\nPre-order traversal: ");
        preorderTraversal(root);
        System.out.print("\nPost-order traversal: ");
        postorderTraversal(root);
        System.out.print("\nLevel-order traversal: ");
        levelOrderTraversal(root);
        System.out.println("\nNode count: " + nodeCount(root));
        System.out.println("Tree height: " + treeHeight(root));
        System.out.println("Contains 15: " + (contains(root, 15) ? "yes" : "no"));

        Node minimum = minimumNode(root);
        Node maximum = maximumNode(root);
        if (minimum != null && maximum != null) {
            System.out.println("Minimum: " + minimum.value
                    + ", maximum: " + maximum.value);
        }
    }
}
