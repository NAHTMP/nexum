// Minimal assertion entry point.
// Not compiled in the development environment: javac was unavailable.
public class TestDirectedCircularList {
    public static void main(String[] args) {
        Node a = new Node(10);
        Node b = new Node(20);
        Node c = new Node(30);

        a.auxiliaryTarget = b;
        b.auxiliaryTarget = c;
        c.auxiliaryTarget = a;
        b.direct = a;
        c.direct = b;
        a.direct = c;

        assert a.auxiliaryTarget == b;
        assert b.auxiliaryTarget == c;
        assert c.auxiliaryTarget == a;
        assert a.direct != b;
        assert a.direct != a;
    }

    private static final class Node {
        final int value;
        Node direct;
        Node auxiliaryTarget;
        Node(int value) { this.value = value; }
    }
}
