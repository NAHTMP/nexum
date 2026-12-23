import java.util.ArrayList;
import java.util.List;

public class DirectedCircularList {
    public static final class AuxiliaryNode {
        public Node target;

        public AuxiliaryNode(Node target) {
            this.target = target;
        }
    }

    public static final class Node {
        public final int value;
        public Node direct;
        public AuxiliaryNode auxiliary;
        public String attachment = "";

        public Node(int value) {
            this.value = value;
        }
    }

    private final List<Node> nodes = new ArrayList<>();
    private Node head;
    private Node tail;
    private Node current;

    private void clearEdges() {
        for (Node node : nodes) {
            node.direct = null;
            node.auxiliary = null;
        }
    }

    private void relink() {
        clearEdges();
        int count = nodes.size();

        if (count == 2) {
            nodes.get(0).auxiliary = new AuxiliaryNode(nodes.get(1));
            nodes.get(1).direct = nodes.get(0);
        } else if (count >= 3) {
            for (int index = 0; index < count; index++) {
                Node node = nodes.get(index);
                node.direct = nodes.get((index + count - 1) % count);
                node.auxiliary =
                        new AuxiliaryNode(nodes.get((index + 1) % count));
            }
        }

        head = count == 0 ? null : nodes.get(0);
        tail = count == 0 ? null : nodes.get(count - 1);
        if (current == null && head != null) {
            current = head;
        }
    }

    public int size() {
        return nodes.size();
    }

    public boolean isEmpty() {
        return nodes.isEmpty();
    }

    public Node getHead() {
        return head;
    }

    public Node getTail() {
        return tail;
    }

    public Node getCurrent() {
        return current;
    }

    public void addNode(int value) {
        nodes.add(new Node(value));
        relink();
    }

    public void append(int value) {
        addNode(value);
    }

    public Node find(int value) {
        for (Node node : nodes) {
            if (node.value == value) {
                return node;
            }
        }
        return null;
    }

    public boolean contains(int value) {
        return find(value) != null;
    }

    public boolean remove(Node node) {
        int index = nodes.indexOf(node);
        if (index < 0) {
            return false;
        }

        boolean removingCurrent = current == node;
        nodes.remove(index);
        node.direct = null;
        node.auxiliary = null;

        if (removingCurrent) {
            current = nodes.isEmpty() ? null : nodes.get(index % nodes.size());
        }
        relink();
        return true;
    }

    public boolean removeValue(int value) {
        Node node = find(value);
        return node != null && remove(node);
    }

    public Node moveForward() {
        if (current == null || current.auxiliary == null) {
            return null;
        }
        current = current.auxiliary.target;
        return current;
    }

    public Node moveBackward() {
        if (current == null || current.direct == null) {
            return null;
        }
        current = current.direct;
        return current;
    }

    public boolean setPointer(int value, String description) {
        Node node = find(value);
        if (node == null) {
            return false;
        }
        node.attachment = description;
        return true;
    }

    public String getPointer(int value) {
        Node node = find(value);
        return node == null ? null : node.attachment;
    }

    public boolean removePointer(int value) {
        Node node = find(value);
        if (node == null) {
            return false;
        }
        node.attachment = "";
        return true;
    }

    public void push(int value) {
        append(value);
    }

    public Integer pop() {
        if (tail == null) {
            return null;
        }
        int value = tail.value;
        remove(tail);
        return value;
    }

    public void enqueue(int value) {
        append(value);
    }

    public Integer dequeue() {
        if (head == null) {
            return null;
        }
        int value = head.value;
        remove(head);
        return value;
    }

    public void traverseForward() {
        traverseForward(System.out);
    }

    public void traverseForward(java.io.PrintStream output) {
        if (isEmpty()) {
            output.println("List is empty");
            return;
        }

        Node node = head;
        for (int step = 0; step < nodes.size(); step++) {
            printNode(node, output);
            output.print(step + 1 == nodes.size() ? "\n" : " -> ");
            node = node.auxiliary == null ? null : node.auxiliary.target;
            if (node == null && step + 1 < nodes.size()) {
                output.println("Broken auxiliary path");
                return;
            }
        }
    }

    public void traverseBackward() {
        traverseBackward(System.out);
    }

    public void traverseBackward(java.io.PrintStream output) {
        if (isEmpty()) {
            output.println("List is empty");
            return;
        }

        Node node = tail;
        for (int step = 0; step < nodes.size(); step++) {
            printNode(node, output);
            output.print(step + 1 == nodes.size() ? "\n" : " -> ");
            node = node.direct;
            if (node == null && step + 1 < nodes.size()) {
                output.println("Broken direct path");
                return;
            }
        }
    }

    public void printEdges() {
        printEdges(System.out);
    }

    public void printEdges(java.io.PrintStream output) {
        for (Node node : nodes) {
            if (node.direct != null) {
                output.println(node.value + " -> " + node.direct.value + " (direct)");
            }
            if (node.auxiliary != null) {
                output.println(node.value + " -> auxiliary -> "
                        + node.auxiliary.target.value);
            }
        }
    }

    private static void printNode(Node node, java.io.PrintStream output) {
        output.print(node.value);
        if (!node.attachment.isEmpty()) {
            output.print(" [" + node.attachment + "]");
        }
    }

    public static void main(String[] args) {
        DirectedCircularList list = new DirectedCircularList();
        list.append(10);
        list.append(20);
        list.append(30);
        list.append(40);

        list.setPointer(10, "Tree A");
        list.setPointer(30, "External cycle");
        System.out.print("Forward traversal: ");
        list.traverseForward();
        System.out.print("Backward traversal: ");
        list.traverseBackward();
        System.out.println("Structural edges:");
        list.printEdges();

        Node selected = list.find(20);
        if (selected != null) {
            list.remove(selected);
        }
        System.out.print("After removing the node with value 20: ");
        list.traverseForward();

        Node moved = list.moveForward();
        if (moved != null) {
            System.out.println("Cursor moved forward to " + moved.value);
        }
        moved = list.moveBackward();
        if (moved != null) {
            System.out.println("Cursor moved backward to " + moved.value);
        }

        DirectedCircularList taskQueue = new DirectedCircularList();
        taskQueue.enqueue(101);
        taskQueue.enqueue(102);
        taskQueue.enqueue(103);
        System.out.println("Dequeued task " + taskQueue.dequeue());

        DirectedCircularList undoStack = new DirectedCircularList();
        undoStack.push(201);
        undoStack.push(202);
        System.out.println("Popped stack value " + undoStack.pop());
    }
}
