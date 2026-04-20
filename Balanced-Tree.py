import matplotlib.pyplot as plt
import matplotlib.animation as animation
import networkx as nx
from collections import deque
import random

class binaryTreeNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None
        self.height = 1  # Properti baru untuk AVL

class AVLTree:
    def __init__(self):
        self.root = None

    # --- Fungsi Pembantu AVL ---
    def get_height(self, node):
        if not node: return 0
        return node.height

    def get_balance(self, node):
        if not node: return 0
        return self.get_height(node.left) - self.get_height(node.right)

    def rotate_right(self, y):
        x = y.left
        T2 = x.right
        # Rotasi
        x.right = y
        y.left = T2
        # Update tinggi
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        x.height = 1 + max(self.get_height(x.left), self.get_height(x.right))
        return x

    def rotate_left(self, x):
        y = x.right
        T2 = y.left
        # Rotasi
        y.left = x
        x.right = T2
        # Update tinggi
        x.height = 1 + max(self.get_height(x.left), self.get_height(x.right))
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        return y

    # --- Insert dengan Re-balancing (Self-Balancing) ---
    def insert(self, value):
        self.root = self._insert_recursive(self.root, value)

    def _insert_recursive(self, node, value):
        # 1. Langkah BST Standar
        if not node: return binaryTreeNode(value)
        if value < node.value:
            node.left = self._insert_recursive(node.left, value)
        else:
            node.right = self._insert_recursive(node.right, value)

        # 2. Update tinggi node leluhur
        node.height = 1 + max(self.get_height(node.left), self.get_height(node.right))

        # 3. Dapatkan faktor keseimbangan
        balance = self.get_balance(node)

        # 4. Jika tidak seimbang, lakukan 4 kasus rotasi
        # Kasus Left Left
        if balance > 1 and value < node.left.value:
            return self.rotate_right(node)
        # Kasus Right Right
        if balance < -1 and value > node.right.value:
            return self.rotate_left(node)
        # Kasus Left Right
        if balance > 1 and value > node.left.value:
            node.left = self.rotate_left(node.left)
            return self.rotate_right(node)
        # Kasus Right Left
        if balance < -1 and value < node.right.value:
            node.right = self.rotate_right(node.right)
            return self.rotate_left(node)

        return node

    # --- Logika Traversal (Sama seperti sebelumnya) ---
    def get_bfs(self):
        path = []
        if not self.root: return path
        queue = deque([self.root])
        while queue:
            node = queue.popleft()
            path.append(node.value)
            if node.left: queue.append(node.left)
            if node.right: queue.append(node.right)
        return path

    def build_graph(self, node, G, pos, x=0, y=0, layer=1):
        if node:
            G.add_node(node.value)
            pos[node.value] = (x, y)
            if node.left:
                G.add_edge(node.value, node.left.value)
                self.build_graph(node.left, G, pos, x - 1/2**layer, y - 1, layer + 1)
            if node.right:
                G.add_edge(node.value, node.right.value)
                self.build_graph(node.right, G, pos, x + 1/2**layer, y - 1, layer + 1)

    def simulate_traversal(self, mode):
        path = self.get_bfs() # Default BFS untuk melihat level seimbang
        G, pos = nx.DiGraph(), {}
        self.build_graph(self.root, G, pos)
        fig, ax = plt.subplots(figsize=(10, 7))

        def update(frame):
            ax.clear()
            colors = ["orange" if n in path[:frame+1] else "skyblue" for n in G.nodes()]
            nx.draw(G, pos, ax=ax, with_labels=True, node_size=1500, node_color=colors, 
                    font_weight="bold", edge_color="gray", arrows=True)
            ax.set_title(f"Simulasi AVL Tree (Self-Balanced)\nMode: {mode}\nKunjungan: {path[:frame+1]}")

        self.ani = animation.FuncAnimation(fig, update, frames=len(path), interval=800, repeat=False)
        plt.show()

def main():
    tree = AVLTree()
    print("=== Simulasi AVL Tree (Self-Balancing) ===")
    try:
        skala = int(input("Masukkan jumlah data (skala): "))
        data_random = random.sample(range(1, 100), skala)
        
        print(f"Data masuk berurutan: {data_random}")
        for x in data_random:
            tree.insert(x)
            
        print("\nMenampilkan hasil pohon yang sudah SEIMBANG (AVL)...")
        tree.simulate_traversal("BFS")
            
    except ValueError:
        print("Input salah!")

if __name__ == "__main__":
    main()