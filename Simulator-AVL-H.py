import sys
import random
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLineEdit, QLabel, QMessageBox)
from PySide6.QtCore import Qt, QCoreApplication, QEventLoop

# --- Logic Node AVL ---
class AVLNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None
        self.height = 1

# --- Logic Tree AVL ---
class AVLTree:
    def __init__(self, draw_callback, wait_callback):
        self.draw_callback = draw_callback
        self.wait_callback = wait_callback

    def get_height(self, node):
        return node.height if node else 0

    def get_balance(self, node):
        return self.get_height(node.left) - self.get_height(node.right) if node else 0

    def rotate_right(self, y):
        x = y.left
        T2 = x.right
        x.right = y
        y.left = T2
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        x.height = 1 + max(self.get_height(x.left), self.get_height(x.right))
        return x

    def rotate_left(self, x):
        y = x.right
        T2 = y.left
        y.left = x
        x.right = T2
        x.height = 1 + max(self.get_height(x.left), self.get_height(x.right))
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        return y

    def insert(self, root, value):
        if not root: return AVLNode(value)
        if value < root.value:
            root.left = self.insert(root.left, value)
        elif value > root.value:
            root.right = self.insert(root.right, value)
        else: return root

        root.height = 1 + max(self.get_height(root.left), self.get_height(root.right))
        balance = self.get_balance(root)

        # Cek Ketidakseimbangan
        if abs(balance) > 1:
            # Highlight node bermasalah
            self.draw_callback(root.value, "salmon") 
            self.wait_callback(f"Deteksi Unbalanced pada {root.value}! Klik Next...")

            # Rebalancing logic
            if balance > 1 and value < root.left.value: # LL Case
                res = self.rotate_right(root)
            elif balance < -1 and value > root.right.value: # RR Case
                res = self.rotate_left(root)
            elif balance > 1 and value > root.left.value: # LR Case
                root.left = self.rotate_left(root.left)
                self.draw_callback(root.value, "orange")
                self.wait_callback("Double Rotation (LR) - Step 1: Left Rotate Child")
                res = self.rotate_right(root)
            elif balance < -1 and value < root.right.value: # RL Case
                root.right = self.rotate_right(root.right)
                self.draw_callback(root.value, "orange")
                self.wait_callback("Double Rotation (RL) - Step 1: Right Rotate Child")
                res = self.rotate_left(root)
            
            self.draw_callback(res.value, "lightgreen")
            self.wait_callback("Rotasi Selesai! Klik Next untuk Final View.")
            return res

        return root

# --- UI Application ---
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("BangOne AVL Visualizer - Manual Step Mode")
        self.tree = AVLTree(self.draw_tree, self.wait_for_next)
        self.root = None
        self.loop = None
        self.setup_ui()

    def setup_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)

        # Controls
        controls = QHBoxLayout()
        self.input_val = QLineEdit()
        self.input_val.setPlaceholderText("Input angka...")
        self.btn_insert = QPushButton("Insert Node")
        self.btn_random = QPushButton("Random")
        self.btn_next = QPushButton("Next Step >>")
        self.btn_next.setStyleSheet("background-color: #d1ffbd; font-weight: bold;")
        self.btn_next.setEnabled(False)
        self.btn_clear = QPushButton("Reset")
        
        controls.addWidget(QLabel("Input:"))
        controls.addWidget(self.input_val)
        controls.addWidget(self.btn_insert)
        controls.addWidget(self.btn_random)
        controls.addWidget(self.btn_next)
        controls.addWidget(self.btn_clear)
        layout.addLayout(controls)

        # Status Label
        self.status_label = QLabel("Status: Ready")
        self.status_label.setStyleSheet("color: blue; font-weight: bold;")
        layout.addWidget(self.status_label)

        # Canvas
        self.figure = plt.figure(figsize=(10, 7))
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)

        # Signals
        self.btn_insert.clicked.connect(self.handle_insert)
        self.btn_random.clicked.connect(self.handle_random)
        self.btn_clear.clicked.connect(self.handle_reset)
        self.btn_next.clicked.connect(self.release_loop)

    def wait_for_next(self, message):
        """Membuat program berhenti sampai tombol Next diklik"""
        self.status_label.setText(f"WAITING: {message}")
        self.btn_next.setEnabled(True)
        self.btn_insert.setEnabled(False) # Kunci input saat proses
        
        self.loop = QEventLoop()
        self.loop.exec() # Menunggu di sini
        
        self.btn_next.setEnabled(False)
        self.btn_insert.setEnabled(True)

    def release_loop(self):
        if self.loop:
            self.loop.quit()

    def handle_insert(self):
        try:
            val = int(self.input_val.text())
            self.root = self.tree.insert(self.root, val)
            self.input_val.clear()
            self.status_label.setText("Status: Seimbang")
            self.draw_tree()
        except ValueError:
            QMessageBox.warning(self, "Error", "Masukkan angka!")

    def handle_random(self):
        val = random.randint(1, 100)
        self.input_val.setText(str(val))
        self.handle_insert()

    def handle_reset(self):
        self.root = None
        self.status_label.setText("Status: Reset")
        self.draw_tree()

    def draw_tree(self, highlight_node=None, color="skyblue"):
        self.figure.clear()
        if not self.root:
            self.canvas.draw()
            return

        G = nx.DiGraph()
        pos = {}
        labels = {}
        self._build_graph(self.root, G, pos, labels)

        ax = self.figure.add_subplot(111)
        
        node_colors = []
        for n in G.nodes():
            original_val = int(n.split('\n')[0])
            if original_val == highlight_node:
                node_colors.append(color)
            else:
                node_colors.append("skyblue")

        nx.draw(G, pos, ax=ax, labels=labels, with_labels=True, node_size=3500, 
                node_color=node_colors, font_size=9, font_weight="bold", 
                arrows=True, edge_color="gray", width=1.5)
        
        self.canvas.draw()
        QCoreApplication.processEvents()

    def _build_graph(self, node, G, pos, labels, x=0, y=0, layer=1):
        if node:
            # Hitung Balance Factor (Selisih H_kiri dan H_kanan)
            bf = self.tree.get_height(node.left) - self.tree.get_height(node.right)
            node_id = f"{node.value}\n(BF:{bf})"
            G.add_node(node_id)
            pos[node_id] = (x, y)
            labels[node_id] = node_id
            
            if node.left:
                left_bf = self.tree.get_height(node.left.left) - self.tree.get_height(node.left.right)
                left_id = f"{node.left.value}\n(BF:{left_bf})"
                G.add_edge(node_id, left_id)
                self._build_graph(node.left, G, pos, labels, x - 1/2**layer, y - 1, layer + 1)
            if node.right:
                right_bf = self.tree.get_height(node.right.left) - self.tree.get_height(node.right.right)
                right_id = f"{node.right.value}\n(BF:{right_bf})"
                G.add_edge(node_id, right_id)
                self._build_graph(node.right, G, pos, labels, x + 1/2**layer, y - 1, layer + 1)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.resize(1100, 850)
    window.show()
    sys.exit(app.exec())