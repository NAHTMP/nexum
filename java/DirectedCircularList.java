import java.util.ArrayList;
import java.util.List;

public class DirectedCircularList {
    public static final class AuxiliaryNode {
        public Node target;
        public AuxiliaryNode(Node target) { this.target = target; }
    }

    public static final class Node {
        public final int value;
        public Node direct;
        public AuxiliaryNode auxiliary;
        public Node(int value) { this.value = value; }
    }

    private final List<Node> nodes = new ArrayList<>();
    private Node head;
    private Node tail;
    private Node current;

    public void add(int value) {
        Node node = new Node(value);
        nodes.add(node);
        if (current == null) current = node;
        relink();
    }

    public boolean remove(Node node) {
        int index = nodes.indexOf(node);
        if (index < 0) return false;
        nodes.remove(index);
        node.direct = null;
        node.auxiliary = null;
        if (current == node) {
            current = nodes.isEmpty() ? null : nodes.get(index % nodes.size());
        }
        relink();
        return true;
    }

    private void relink() {
        int count = nodes.size();
        for (Node node : nodes) {
            node.direct = null;
            node.auxiliary = null;
        }
        if (count == 2) {
            nodes.get(0).auxiliary = new AuxiliaryNode(nodes.get(1));
            nodes.get(1).direct = nodes.get(0);
        } else if (count >= 3) {
            for (int i = 0; i < count; i++) {
                nodes.get(i).direct = nodes.get((i + count - 1) % count);
                nodes.get(i).auxiliary = new AuxiliaryNode(nodes.get((i + 1) % count));
            }
        }
        head = count > 0 ? nodes.get(0) : null;
        tail = count > 0 ? nodes.get(count - 1) : null;
    }

    public Node getHead() { return head; }
}
