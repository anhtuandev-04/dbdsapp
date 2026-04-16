"""
B-Tree visualization widget using QPainter.
Draws the B-Tree structure graphically showing nodes and edges.
"""
from PyQt6.QtWidgets import QWidget, QScrollArea, QVBoxLayout
from PyQt6.QtGui import QPainter, QColor, QPen, QFont, QFontMetrics, QPainterPath
from PyQt6.QtCore import Qt, QRectF, QPointF, QSize


class BTreeCanvas(QWidget):
    """Canvas widget that draws the B-Tree."""

    NODE_HEIGHT = 36
    KEY_WIDTH = 64
    H_SPACING = 20   # Horizontal spacing between sibling nodes
    V_SPACING = 60   # Vertical spacing between levels
    PADDING = 30      # Padding around the tree

    # Colors
    COLOR_NODE_BG = QColor("#ffffff")
    COLOR_NODE_BORDER = QColor("#4a90d9")
    COLOR_NODE_HIGHLIGHT_BG = QColor("#fff3cd")
    COLOR_NODE_HIGHLIGHT_BORDER = QColor("#f0ad4e")
    COLOR_KEY_TEXT = QColor("#2c3e50")
    COLOR_EDGE = QColor("#7f8c8d")
    COLOR_EMPTY_TEXT = QColor("#95a5a6")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.tree = None
        self.node_positions = {}  # node -> (x, y, width)
        self.setMinimumSize(400, 200)

    def set_tree(self, tree):
        self.tree = tree
        self._calculate_layout()
        self.update()

    def _calculate_layout(self):
        """Calculate positions for all nodes."""
        self.node_positions = {}
        if self.tree is None or self.tree.is_empty():
            self.setMinimumSize(400, 200)
            return

        # Calculate subtree widths
        widths = {}
        self._calc_subtree_width(self.tree.root, widths)

        # Position the root and recursively position children
        total_width = widths.get(id(self.tree.root), self.KEY_WIDTH)
        tree_height = self._tree_height(self.tree.root)

        canvas_w = max(400, total_width + 2 * self.PADDING)
        canvas_h = max(200, tree_height * (self.NODE_HEIGHT + self.V_SPACING) + 2 * self.PADDING)

        self.setMinimumSize(int(canvas_w), int(canvas_h))

        root_x = canvas_w / 2
        root_y = self.PADDING + self.NODE_HEIGHT / 2

        self._position_node(self.tree.root, root_x, root_y, widths)

    def _node_width(self, node):
        """Width of a single node based on number of keys."""
        if not node.keys:
            return self.KEY_WIDTH
        return max(self.KEY_WIDTH, len(node.keys) * self.KEY_WIDTH)

    def _calc_subtree_width(self, node, widths):
        """Calculate the width needed for a subtree rooted at node."""
        nw = self._node_width(node)
        if node.leaf or not node.children:
            widths[id(node)] = nw
            return nw

        total_children_width = 0
        for child in node.children:
            child_width = self._calc_subtree_width(child, widths)
            total_children_width += child_width

        total_children_width += (len(node.children) - 1) * self.H_SPACING
        subtree_width = max(nw, total_children_width)
        widths[id(node)] = subtree_width
        return subtree_width

    def _position_node(self, node, cx, cy, widths):
        """Position a node and its children."""
        nw = self._node_width(node)
        self.node_positions[id(node)] = (cx, cy, nw, node)

        if node.leaf or not node.children:
            return

        # Calculate total width of children
        children_widths = [widths[id(c)] for c in node.children]
        total_width = sum(children_widths) + (len(node.children) - 1) * self.H_SPACING

        # Start position for first child
        start_x = cx - total_width / 2

        child_y = cy + self.NODE_HEIGHT + self.V_SPACING

        for i, child in enumerate(node.children):
            child_cx = start_x + children_widths[i] / 2
            self._position_node(child, child_cx, child_y, widths)
            start_x += children_widths[i] + self.H_SPACING

    def _tree_height(self, node):
        if node.leaf or not node.children:
            return 1
        return 1 + max(self._tree_height(c) for c in node.children)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Fill background
        painter.fillRect(self.rect(), QColor("#f8f9fa"))

        if self.tree is None or self.tree.is_empty():
            painter.setPen(self.COLOR_EMPTY_TEXT)
            font = QFont("Segoe UI", 12)
            painter.setFont(font)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Cây chỉ mục trống")
            painter.end()
            return

        # Draw edges first (behind nodes)
        self._draw_edges(painter, self.tree.root)

        # Draw nodes
        self._draw_nodes(painter, self.tree.root)

        painter.end()

    def _draw_edges(self, painter, node):
        """Draw edges from parent to children."""
        if node.leaf or not node.children:
            return

        parent_pos = self.node_positions.get(id(node))
        if parent_pos is None:
            return

        px, py, pw, _ = parent_pos

        pen = QPen(self.COLOR_EDGE, 1.5)
        painter.setPen(pen)

        for child in node.children:
            child_pos = self.node_positions.get(id(child))
            if child_pos is None:
                continue
            cx, cy, cw, _ = child_pos

            # Draw line from bottom of parent to top of child
            painter.drawLine(
                QPointF(px, py + self.NODE_HEIGHT / 2),
                QPointF(cx, cy - self.NODE_HEIGHT / 2)
            )
            self._draw_edges(painter, child)

    def _draw_nodes(self, painter, node):
        """Draw a node and recursively draw children."""
        pos = self.node_positions.get(id(node))
        if pos is None:
            return

        x, y, w, n = pos
        h = self.NODE_HEIGHT

        # Determine colors based on highlight
        if n.highlighted:
            bg = self.COLOR_NODE_HIGHLIGHT_BG
            border = self.COLOR_NODE_HIGHLIGHT_BORDER
        else:
            bg = self.COLOR_NODE_BG
            border = self.COLOR_NODE_BORDER

        rect = QRectF(x - w / 2, y - h / 2, w, h)

        # Draw node background with rounded corners
        path = QPainterPath()
        path.addRoundedRect(rect, 6, 6)
        painter.fillPath(path, bg)
        painter.setPen(QPen(border, 2))
        painter.drawPath(path)

        # Draw key separators and keys
        font = QFont("Consolas", 10, QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(self.COLOR_KEY_TEXT)

        num_keys = len(n.keys)
        if num_keys > 0:
            key_cell_w = w / num_keys
            for i, (key_val, _) in enumerate(n.keys):
                key_rect = QRectF(x - w / 2 + i * key_cell_w, y - h / 2, key_cell_w, h)
                text = str(key_val)
                if len(text) > 8:
                    text = text[:7] + "…"
                painter.drawText(key_rect, Qt.AlignmentFlag.AlignCenter, text)

                # Draw separator line between keys
                if i > 0:
                    sep_x = x - w / 2 + i * key_cell_w
                    painter.setPen(QPen(border, 1))
                    painter.drawLine(QPointF(sep_x, y - h / 2 + 4), QPointF(sep_x, y + h / 2 - 4))
                    painter.setPen(self.COLOR_KEY_TEXT)

        # Draw children
        if not n.leaf:
            for child in n.children:
                self._draw_nodes(painter, child)


class BTreeVisualization(QScrollArea):
    """Scrollable B-Tree visualization widget."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.canvas = BTreeCanvas()
        self.setWidget(self.canvas)
        self.setWidgetResizable(False)
        self.setStyleSheet("QScrollArea { border: 1px solid #ddd; background: #f8f9fa; }")

    def set_tree(self, tree):
        self.canvas.set_tree(tree)

    def refresh(self):
        self.canvas._calculate_layout()
        self.canvas.update()
