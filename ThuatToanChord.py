import hashlib

def hash_fn(key, m=6):
    """Hàm băm đơn giản, ánh xạ key vào không gian [0, 2^m-1]"""
    return int(hashlib.sha1(str(key).encode()).hexdigest(), 16) % (2**m)


class Node:
    def __init__(self, node_id, m=6):
        self.id = node_id
        self.m = m
        self.successor = self
        self.predecessor = None
        self.finger = [self for _ in range(m)]

    def join(self, existing_node):
        if existing_node:
            self.init_finger_table(existing_node)
            self.update_others()
        else:
            for i in range(self.m):
                self.finger[i] = self
            self.predecessor = self
            self.successor = self

    def init_finger_table(self, existing_node):
        self.finger[0] = existing_node.find_successor((self.id + 1) % (2**self.m))
        self.successor = self.finger[0]
        self.predecessor = self.successor.predecessor
        self.successor.predecessor = self
        for i in range(self.m - 1):
            start = (self.id + 2**i) % (2**self.m)
            if self.in_range(start, self.id, self.finger[i].id):
                self.finger[i+1] = self.finger[i]
            else:
                self.finger[i+1] = existing_node.find_successor(start)

    def update_others(self):
        for i in range(self.m):
            pred = self.find_predecessor((self.id - 2**i + 2**self.m) % (2**self.m))
            pred.update_finger_table(self, i)

    def update_finger_table(self, s, i):
        if self.in_range(s.id, self.id, self.finger[i].id) or self.id == self.finger[i].id:
            self.finger[i] = s
            pred = self.predecessor
            pred.update_finger_table(s, i)

    def find_successor(self, key_id):
        pred = self.find_predecessor(key_id)
        return pred.successor

    def find_predecessor(self, key_id):
        node = self
        while not self.in_range(key_id, node.id, node.successor.id, inclusive_end=True):
            node = node.closest_preceding_node(key_id)
        return node

    def closest_preceding_node(self, key_id):
        for i in reversed(range(self.m)):
            if self.in_range(self.finger[i].id, self.id, key_id):
                return self.finger[i]
        return self

    @staticmethod
    def in_range(value, start, end, inclusive_end=False):
        if start < end:
            return start < value < end or (inclusive_end and value == end)
        else:
            return value > start or value < end or (inclusive_end and value == end)

    def __repr__(self):
        return f"Node({self.id})"


#Test case
def test_chord():
    m = 6  # không gian định danh [0..63]
    node1 = Node(hash_fn("A", m), m)
    node1.join(None)

    node2 = Node(hash_fn("B", m), m)
    node2.join(node1)

    node3 = Node(hash_fn("C", m), m)
    node3.join(node1)

    print("Các node trong hệ thống:")
    for node in [node1, node2, node3]:
        print(f"{node} successor={node.successor.id}, predecessor={node.predecessor.id}")

    # Test tìm key
    key = "hello"
    key_id = hash_fn(key, m)
    owner = node1.find_successor(key_id)
    print(f"Key '{key}' (id={key_id}) được gán cho node {owner.id}")


test_chord()
