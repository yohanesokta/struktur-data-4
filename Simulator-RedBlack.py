import sys
import random
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLineEdit, QLabel, QMessageBox)
from PySide6.QtCore import Qt, QCoreApplication, QEventLoop

# --- Logic Node Red-Black ---
class RBNode:
    def __init__(self, value, color='red'):
        self.value = value
        self.color = color # 'red' atau 'black'
        self.left = None
        self.right = None

# --- Logic Tree Red-Black (LLRB Pattern) ---
class RedBlackTree:
    def __init__(self, draw_callback, wait_callback):
        self.draw_callback = draw_callback
        self.wait_callback = wait_callback
        self.root = None

    def is_red(self, node):
        if node is None: return False
        return node.color == 'red'

    def rotate_left(self, h):
        x = h.right
        h.right = x.left
        x.left = h
        x.color = h.color
        h.color = 'red'
        return x

    def rotate_right(self, h):
        x = h.left
        h.left = x.right
        x.right = h
        x.color = h.color
        h.color = 'red'
        return x

    def flip_colors(self, h):
        h.color = 'red'
        h.left.color = 'black'
        h.right.color = 'black'

    def insert(self, value):
        self.root = self._insert(self.root, value)
        if self.root:
            self.root.color = 'black'

    def _insert(self, node, value):
        if node is None:
            return RBNode(value, 'red')

        if value < node.value:
            node.left = self._insert(node.left, value)
        elif value > node.value:
            node.right = self._insert(node.right, value)
        
        # --- Strategi Penyeimbangan LLRB (Step-by-Step Visualization) ---
        
        # 1. Right child merah, left child hitam -> Rotate Left
        if self.is_red(node.right) and not self.is_red(node.left):
            self.draw_callback(node.value, "orange")
            self.wait_callback("Right Child Merah -> Rotate Left")
            node = self.rotate_left(node)

        # 2. Left child merah dan cucu kiri merah -> Rotate Right
        if self.is_red(node.left) and self.is_red(node.left.left):
            self.draw_callback(node.value, "orange")
            self.wait_callback("Double Red Kiri -> Rotate Right")
            node = self.rotate_right(node)

        # 3. Kedua child merah -> Flip Colors
        if self.is_red(node.left) and self.is_red(node.right):
            self.draw_callback(node.value, "salmon")
            self.wait_callback("Kedua Child Merah -> Flip Colors")
            self.flip_colors(node)

        return node

# --- UI Application ---
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("BangOne Red-Black Tree Visualizer (LLRB)")
        self.tree = RedBlackTree(self.draw_tree, self.wait_for_next)
        self.loop = None
        self.setup_ui()

    def setup_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)

        controls = QHBoxLayout()
        self.input_val = QLineEdit()
        self.input_val.setPlaceholderText("Input angka...")
        
        self.btn_insert = QPushButton("Insert Node")
        self.btn_random = QPushButton("Insert Random")
        self.btn_next = QPushButton("Next Step >>")
        self.btn_next.setStyleSheet("background-color: #ffcccc; font-weight: bold;")
        self.btn_next.setEnabled(False)
        self.btn_clear = QPushButton("Reset")
        
        controls.addWidget(QLabel("Input:"))
        controls.addWidget(self.input_val)
        controls.addWidget(self.btn_insert)
        controls.addWidget(self.btn_random) # Tambahkan tombol Random
        controls.addWidget(self.btn_next)
        controls.addWidget(self.btn_clear)
        layout.addLayout(controls)

        self.status_label = QLabel("Status: Ready (Akar selalu Hitam, Node baru Merah)")
        self.status_label.setStyleSheet("color: darkred; font-weight: bold;")
        layout.addWidget(self.status_label)

        self.figure = plt.figure(figsize=(10, 7))
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)

        # Connect signals
        self.btn_insert.clicked.connect(self.handle_insert)
        self.btn_random.clicked.connect(self.handle_random) # Hubungkan ke fungsi random
        self.btn_next.clicked.connect(self.release_loop)
        self.btn_clear.clicked.connect(self.handle_reset)

    def wait_for_next(self, message):
        self.status_label.setText(f"PROSES: {message}")
        self.btn_next.setEnabled(True)
        self.btn_insert.setEnabled(False)
        self.btn_random.setEnabled(False) # Kunci tombol saat proses
        self.draw_tree() 
        self.loop = QEventLoop()
        self.loop.exec()
        self.btn_next.setEnabled(False)
        self.btn_insert.setEnabled(True)
        self.btn_random.setEnabled(True)

    def release_loop(self):
        if self.loop: self.loop.quit()

    def handle_insert(self):
        try:
            val = int(self.input_val.text())
            self.tree.insert(val)
            self.input_val.clear()
            self.status_label.setText("Status: Seimbang (Aturan Red-Black Terpenuhi)")
            self.draw_tree()
        except ValueError:
            QMessageBox.warning(self, "Error", "Masukkan angka!")

    def handle_random(self):
        """Menghasilkan angka acak 1-100 dan memproses inputnya"""
        val = random.randint(1, 100)
        self.input_val.setText(str(val))
        self.handle_insert()

    def handle_reset(self):
        self.tree.root = None
        self.status_label.setText("Status: Pohon direset.")
        self.draw_tree()

    def draw_tree(self, highlight_node=None, h_color="gold"):
        self.figure.clear()
        if not self.tree.root:
            self.canvas.draw()
            return

        G = nx.DiGraph()
        pos = {}
        colors_map = {} 
        
        self._build_graph(self.tree.root, G, pos, colors_map)

        ax = self.figure.add_subplot(111)
        
        node_colors = []
        for n in G.nodes():
            val = int(n)
            if val == highlight_node:
                node_colors.append(h_color)
            else:
                node_colors.append('lightcoral' if colors_map[n] == 'red' else 'gray')

        nx.draw(G, pos, ax=ax, with_labels=True, node_size=2500, 
                node_color=node_colors, font_color="white", font_weight="bold", 
                arrows=True, edge_color="black", width=1.5)
        
        self.canvas.draw()
        QCoreApplication.processEvents()

    def _build_graph(self, node, G, pos, colors_map, x=0, y=0, layer=1):
        if node:
            node_id = str(node.value)
            G.add_node(node_id)
            pos[node_id] = (x, y)
            colors_map[node_id] = node.color
            
            if node.left:
                G.add_edge(node_id, str(node.left.value))
                self._build_graph(node.left, G, pos, colors_map, x - 1/2**layer, y - 1, layer + 1)
            if node.right:
                G.add_edge(node_id, str(node.right.value))
                self._build_graph(node.right, G, pos, colors_map, x + 1/2**layer, y - 1, layer + 1)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.resize(1100, 850)
    window.show()
    sys.exit(app.exec())