import java.util.HashSet;
import java.util.Set;

public class BinarySearchTree {
    public static final class Node {
        public final int value;
        public Node left;
        public Node right;
        public Node(int value) { this.value = value; }
    }

    public static void insert(Node root, int value) {
        if (value == root.value) return;
        if (value < root.value) {
            if (root.left == null) root.left = new Node(value);
            else insert(root.left, value);
        } else {
            if (root.right == null) root.right = new Node(value);
            else insert(root.right, value);
        }
    }
}
