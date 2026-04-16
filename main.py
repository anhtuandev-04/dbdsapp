"""
Simple DBMS Simulator - Student Management System
Uses B-Tree (order 3) index for fast search operations.
Built with PyQt6 - basic UI components only.
"""
import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QComboBox, QGroupBox, QSplitter, QMessageBox, QHeaderView,
    QFrame, QTextEdit, QTabWidget, QStatusBar, QToolBar, QSizePolicy
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QFont, QColor

from btree import BTree
from btree_widget import BTreeVisualization
from icons import get_icon, get_app_icon


class StudentDBMS(QMainWindow):
    """Main application window."""

    # Student fields definition
    FIELDS = [
        ("student_id", "Mã SV", str),
        ("name", "Họ và Tên", str),
        ("gender", "Giới tính", str),
        ("dob", "Ngày sinh", str),
        ("major", "Ngành học", str),
        ("class_name", "Lớp", str),
        ("gpa", "Điểm TB", str),
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hệ quản trị CSDL đơn giản - Quản lý Sinh viên")
        self.setMinimumSize(1200, 750)
        self.setWindowIcon(get_app_icon())

        # Data storage: dict of student_id -> record dict
        self.data_store = {}

        # B-Tree indexes (order 3 → t=2)
        self.index_id = BTree(t=2)       # Index on student_id
        self.index_name = BTree(t=2)     # Index on name

        # Operation log
        self.op_log = []

        self._init_ui()
        self._load_sample_data()

    def _init_ui(self):
        """Initialize the user interface."""
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)

        # --- Toolbar ---
        toolbar = QToolBar("Thao tác")
        toolbar.setIconSize(QSize(22, 22))
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        act_add = QAction(get_icon("add", 22), "Thêm SV", self)
        act_add.triggered.connect(self._on_add)
        toolbar.addAction(act_add)

        act_edit = QAction(get_icon("edit", 22), "Sửa SV", self)
        act_edit.triggered.connect(self._on_edit)
        toolbar.addAction(act_edit)

        act_del = QAction(get_icon("delete", 22), "Xóa SV", self)
        act_del.triggered.connect(self._on_delete)
        toolbar.addAction(act_del)

        toolbar.addSeparator()

        act_sample = QAction(get_icon("sample", 22), "Dữ liệu mẫu", self)
        act_sample.triggered.connect(self._load_sample_data)
        toolbar.addAction(act_sample)

        act_clear = QAction(get_icon("clear", 22), "Xóa tất cả", self)
        act_clear.triggered.connect(self._clear_all)
        toolbar.addAction(act_clear)

        # --- Top section: Input form + Search ---
        top_layout = QHBoxLayout()

        # Input form
        form_group = QGroupBox("Thông tin Sinh viên")
        form_layout = QVBoxLayout(form_group)

        self.inputs = {}
        row_layout = None
        for i, (field_key, field_label, _) in enumerate(self.FIELDS):
            if i % 3 == 0:
                row_layout = QHBoxLayout()
                form_layout.addLayout(row_layout)

            lbl = QLabel(f"{field_label}:")
            lbl.setFixedWidth(70)

            if field_key == "gender":
                inp = QComboBox()
                inp.addItems(["Nam", "Nữ"])
                inp.setFixedWidth(120)
            else:
                inp = QLineEdit()
                inp.setFixedWidth(120)
                if field_key == "student_id":
                    inp.setPlaceholderText("VD: SV001")
                elif field_key == "name":
                    inp.setPlaceholderText("VD: Nguyễn Văn A")

            self.inputs[field_key] = inp
            row_layout.addWidget(lbl)
            row_layout.addWidget(inp)

        if row_layout:
            row_layout.addStretch()

        # Buttons for add/edit/delete
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton(get_icon("add", 18), " Thêm")
        self.btn_add.clicked.connect(self._on_add)
        self.btn_edit = QPushButton(get_icon("edit", 18), " Sửa")
        self.btn_edit.clicked.connect(self._on_edit)
        self.btn_delete = QPushButton(get_icon("delete", 18), " Xóa theo Mã SV")
        self.btn_delete.clicked.connect(self._on_delete)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addStretch()
        form_layout.addLayout(btn_layout)

        top_layout.addWidget(form_group, stretch=2)

        # Search box
        search_group = QGroupBox("Tìm kiếm")
        search_layout = QVBoxLayout(search_group)

        s1 = QHBoxLayout()
        s1.addWidget(QLabel("Tìm theo:"))
        self.search_mode = QComboBox()
        self.search_mode.addItems(["Mã SV", "Họ và Tên"])
        s1.addWidget(self.search_mode)
        search_layout.addLayout(s1)

        s2 = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Nhập từ khóa...")
        self.search_input.returnPressed.connect(self._on_search)
        s2.addWidget(self.search_input)
        search_layout.addLayout(s2)

        s3 = QHBoxLayout()
        self.btn_search = QPushButton(get_icon("search", 18), " Tìm kiếm")
        self.btn_search.clicked.connect(self._on_search)
        self.btn_clear_search = QPushButton(get_icon("refresh", 18), " Hiện tất cả")
        self.btn_clear_search.clicked.connect(self._refresh_table)
        s3.addWidget(self.btn_search)
        s3.addWidget(self.btn_clear_search)
        search_layout.addLayout(s3)
        search_layout.addStretch()

        top_layout.addWidget(search_group, stretch=1)
        main_layout.addLayout(top_layout)

        # --- Bottom section: Table + B-Tree visualization ---
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Data table
        table_group = QGroupBox("Bảng dữ liệu gốc (Data Store)")
        table_layout = QVBoxLayout(table_group)
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.FIELDS))
        self.table.setHorizontalHeaderLabels([f[1] for f in self.FIELDS])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.itemSelectionChanged.connect(self._on_table_selection)
        table_layout.addWidget(self.table)

        self.lbl_table_count = QLabel("Tổng: 0 bản ghi")
        table_layout.addWidget(self.lbl_table_count)

        splitter.addWidget(table_group)

        # B-Tree visualization tabs
        tree_group = QGroupBox("Cây chỉ mục B-Tree (Bậc 3)")
        tree_layout = QVBoxLayout(tree_group)

        self.tree_tabs = QTabWidget()
        self.tree_tabs.setTabPosition(QTabWidget.TabPosition.North)

        # Tab for ID index
        self.tree_viz_id = BTreeVisualization()
        self.tree_tabs.addTab(self.tree_viz_id, get_icon("tree", 18), "Index: Mã SV")

        # Tab for Name index
        self.tree_viz_name = BTreeVisualization()
        self.tree_tabs.addTab(self.tree_viz_name, get_icon("tree", 18), "Index: Họ Tên")

        tree_layout.addWidget(self.tree_tabs)

        # Info label
        info_label = QLabel("💡 Nút vàng = kết quả tìm kiếm | B-Tree bậc 3: tối đa 2 khóa/nút, 3 con/nút")
        info_label.setStyleSheet("color: #666; font-size: 11px; padding: 2px;")
        tree_layout.addWidget(info_label)

        splitter.addWidget(tree_group)
        splitter.setSizes([500, 500])

        main_layout.addWidget(splitter, stretch=1)

        # --- Operation log ---
        log_group = QGroupBox("Nhật ký thao tác")
        log_layout = QVBoxLayout(log_group)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(120)
        self.log_text.setFont(QFont("Consolas", 9))
        log_layout.addWidget(self.log_text)
        main_layout.addWidget(log_group)

        # Status bar
        self.statusBar().showMessage("Sẵn sàng")

    def _log(self, message):
        """Add a message to the operation log."""
        self.op_log.append(message)
        self.log_text.append(message)
        # Auto scroll to bottom
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _get_form_data(self):
        """Get data from the input form as a dict."""
        record = {}
        for field_key, field_label, _ in self.FIELDS:
            widget = self.inputs[field_key]
            if isinstance(widget, QComboBox):
                record[field_key] = widget.currentText()
            else:
                record[field_key] = widget.text().strip()
        return record

    def _clear_form(self):
        """Clear all input fields."""
        for field_key, _, _ in self.FIELDS:
            widget = self.inputs[field_key]
            if isinstance(widget, QComboBox):
                widget.setCurrentIndex(0)
            else:
                widget.clear()

    def _on_add(self):
        """Add a student record."""
        record = self._get_form_data()

        if not record["student_id"]:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập Mã SV!")
            return
        if not record["name"]:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập Họ và Tên!")
            return

        sid = record["student_id"]
        if sid in self.data_store:
            QMessageBox.warning(self, "Lỗi", f"Mã SV '{sid}' đã tồn tại!")
            return

        # Add to data store
        self.data_store[sid] = record

        # Add to B-Tree indexes
        self.index_id.insert(sid, record)

        # For name index, use name as key
        name_key = record["name"]
        self.index_name.insert(name_key, record)

        self._log(f"✅ THÊM: Đã thêm sinh viên {sid} - {record['name']}")
        self._log(f"   → Chèn khóa '{sid}' vào Index Mã SV")
        self._log(f"   → Chèn khóa '{name_key}' vào Index Họ Tên")

        self._refresh_table()
        self._refresh_trees()
        self._clear_form()
        self.statusBar().showMessage(f"Đã thêm sinh viên {sid}")

    def _on_edit(self):
        """Edit/update an existing student record."""
        record = self._get_form_data()
        sid = record["student_id"]

        if not sid:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập Mã SV của sinh viên cần sửa!")
            return

        if sid not in self.data_store:
            QMessageBox.warning(self, "Lỗi", f"Không tìm thấy sinh viên có Mã SV '{sid}'!")
            return

        if not record["name"]:
            QMessageBox.warning(self, "Lỗi", "Họ và Tên không được để trống!")
            return

        old_record = self.data_store[sid]
        old_name = old_record["name"]
        new_name = record["name"]

        # Update data store
        self.data_store[sid] = record

        self._log(f"✏️ SỬA: Cập nhật sinh viên {sid}")

        # Update B-Tree ID index (update the record pointer in-place)
        result = self.index_id.search(sid)
        if result:
            node, idx = result
            node.keys[idx] = (sid, record)
            node.highlighted = False
            self._log(f"   → Cập nhật bản ghi tại khóa '{sid}' trong Index Mã SV")

        # Update B-Tree Name index (if name changed, need delete + re-insert)
        if old_name != new_name:
            self.index_name.delete(old_name)
            self.index_name.insert(new_name, record)
            self._log(f"   → Tên thay đổi: xóa khóa '{old_name}' → chèn khóa '{new_name}' trong Index Họ Tên")
        else:
            # Name unchanged, just update record pointer
            result = self.index_name.search(old_name)
            if result:
                node, idx = result
                node.keys[idx] = (old_name, record)
                node.highlighted = False
            self._log(f"   → Cập nhật bản ghi tại khóa '{old_name}' trong Index Họ Tên (tên không đổi)")

        # Show what changed
        changes = []
        for fk, fl, _ in self.FIELDS:
            old_val = old_record.get(fk, "")
            new_val = record.get(fk, "")
            if old_val != new_val:
                changes.append(f"{fl}: '{old_val}' → '{new_val}'")
        if changes:
            self._log(f"   → Thay đổi: {', '.join(changes)}")
        else:
            self._log(f"   → Không có thay đổi nào")

        self._refresh_table()
        self._refresh_trees()
        self.statusBar().showMessage(f"Đã cập nhật sinh viên {sid}")

    def _on_delete(self):
        """Delete a student record by ID."""
        sid = self.inputs["student_id"].text().strip()

        # If no ID in form, try selected row
        if not sid:
            selected = self.table.selectedItems()
            if selected:
                row = selected[0].row()
                sid = self.table.item(row, 0).text()

        if not sid:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập Mã SV cần xóa hoặc chọn một dòng trong bảng!")
            return

        if sid not in self.data_store:
            QMessageBox.warning(self, "Lỗi", f"Không tìm thấy sinh viên có Mã SV '{sid}'!")
            return

        record = self.data_store[sid]
        name = record["name"]

        # Confirm deletion
        reply = QMessageBox.question(
            self, "Xác nhận",
            f"Bạn có chắc muốn xóa sinh viên:\n{sid} - {name}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        # Delete from data store
        del self.data_store[sid]

        # Delete from B-Tree indexes
        self.index_id.delete(sid)
        self.index_name.delete(name)

        self._log(f"❌ XÓA: Đã xóa sinh viên {sid} - {name}")
        self._log(f"   → Xóa khóa '{sid}' khỏi Index Mã SV")
        self._log(f"   → Xóa khóa '{name}' khỏi Index Họ Tên")

        self._refresh_table()
        self._refresh_trees()
        self._clear_form()
        self.statusBar().showMessage(f"Đã xóa sinh viên {sid}")

    def _on_search(self):
        """Search for students."""
        keyword = self.search_input.text().strip()
        if not keyword:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập từ khóa tìm kiếm!")
            return

        mode = self.search_mode.currentText()

        # Clear previous highlights
        self.index_id.clear_highlights()
        self.index_name.clear_highlights()

        results = []

        if mode == "Mã SV":
            self._log(f"🔍 TÌM KIẾM: Tìm theo Mã SV = '{keyword}' (sử dụng B-Tree Index)")
            result = self.index_id.search(keyword)
            if result:
                node, idx = result
                record = node.keys[idx][1]
                results.append(record)
                self._log(f"   → Tìm thấy trong B-Tree Index Mã SV → node chứa khóa '{keyword}'")
            else:
                self._log(f"   → Không tìm thấy khóa '{keyword}' trong B-Tree Index")
        else:
            # Search by name - partial match
            self._log(f"🔍 TÌM KIẾM: Tìm theo Họ Tên chứa '{keyword}'")
            # For exact match on name index
            result = self.index_name.search(keyword)
            if result:
                node, idx = result
                record = node.keys[idx][1]
                results.append(record)
                self._log(f"   → Tìm thấy chính xác trong B-Tree Index Họ Tên")
            else:
                # Partial match - scan all records
                for sid, rec in self.data_store.items():
                    if keyword.lower() in rec["name"].lower():
                        results.append(rec)
                if results:
                    self._log(f"   → Tìm thấy {len(results)} kết quả (quét toàn bộ dữ liệu - partial match)")
                else:
                    self._log(f"   → Không tìm thấy kết quả nào")

        # Update table with results
        self._update_table(results)
        self._refresh_trees()

        if results:
            self.statusBar().showMessage(f"Tìm thấy {len(results)} kết quả")
            self._log(f"   → Kết quả: {len(results)} sinh viên")
        else:
            self.statusBar().showMessage("Không tìm thấy kết quả")

    def _on_table_selection(self):
        """When a table row is selected, populate the form."""
        selected = self.table.selectedItems()
        if not selected:
            return
        row = selected[0].row()
        for col, (field_key, _, _) in enumerate(self.FIELDS):
            item = self.table.item(row, col)
            if item:
                widget = self.inputs[field_key]
                if isinstance(widget, QComboBox):
                    idx = widget.findText(item.text())
                    if idx >= 0:
                        widget.setCurrentIndex(idx)
                else:
                    widget.setText(item.text())

    def _update_table(self, records):
        """Update the table with given records."""
        self.table.setRowCount(len(records))
        for row, record in enumerate(records):
            for col, (field_key, _, _) in enumerate(self.FIELDS):
                item = QTableWidgetItem(str(record.get(field_key, "")))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, col, item)
        self.lbl_table_count.setText(f"Hiển thị: {len(records)} / Tổng: {len(self.data_store)} bản ghi")

    def _refresh_table(self):
        """Refresh the table showing all records."""
        self.index_id.clear_highlights()
        self.index_name.clear_highlights()
        records = list(self.data_store.values())
        self._update_table(records)
        self._refresh_trees()

    def _refresh_trees(self):
        """Refresh B-Tree visualizations."""
        self.tree_viz_id.set_tree(self.index_id)
        self.tree_viz_name.set_tree(self.index_name)

    def _clear_all(self):
        """Clear all data."""
        reply = QMessageBox.question(
            self, "Xác nhận",
            "Bạn có chắc muốn xóa TOÀN BỘ dữ liệu?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        self.data_store.clear()
        self.index_id = BTree(t=2)
        self.index_name = BTree(t=2)
        self._log("🗑️ XÓA TẤT CẢ: Đã xóa toàn bộ dữ liệu và tái tạo B-Tree")
        self._refresh_table()
        self._clear_form()
        self.statusBar().showMessage("Đã xóa tất cả dữ liệu")

    def _load_sample_data(self):
        """Load sample student data."""
        # Clear existing data first
        self.data_store.clear()
        self.index_id = BTree(t=2)
        self.index_name = BTree(t=2)

        samples = [
            {"student_id": "SV001", "name": "Nguyễn Văn An", "gender": "Nam",
             "dob": "15/03/2003", "major": "CNTT", "class_name": "CNTT01", "gpa": "3.2"},
            {"student_id": "SV002", "name": "Trần Thị Bình", "gender": "Nữ",
             "dob": "22/07/2003", "major": "CNTT", "class_name": "CNTT01", "gpa": "3.5"},
            {"student_id": "SV003", "name": "Lê Hoàng Cường", "gender": "Nam",
             "dob": "10/01/2004", "major": "KTPM", "class_name": "KTPM01", "gpa": "3.8"},
            {"student_id": "SV004", "name": "Phạm Minh Đức", "gender": "Nam",
             "dob": "05/11/2003", "major": "HTTT", "class_name": "HTTT01", "gpa": "2.9"},
            {"student_id": "SV005", "name": "Hoàng Thị Hà", "gender": "Nữ",
             "dob": "18/09/2004", "major": "CNTT", "class_name": "CNTT02", "gpa": "3.6"},
            {"student_id": "SV006", "name": "Vũ Đình Khôi", "gender": "Nam",
             "dob": "02/06/2003", "major": "KHMT", "class_name": "KHMT01", "gpa": "3.1"},
            {"student_id": "SV007", "name": "Đặng Thùy Linh", "gender": "Nữ",
             "dob": "28/12/2004", "major": "KTPM", "class_name": "KTPM01", "gpa": "3.9"},
            {"student_id": "SV008", "name": "Bùi Quang Nam", "gender": "Nam",
             "dob": "14/08/2003", "major": "MMT", "class_name": "MMT01", "gpa": "2.7"},
            {"student_id": "SV009", "name": "Ngô Thanh Phương", "gender": "Nữ",
             "dob": "09/04/2004", "major": "HTTT", "class_name": "HTTT01", "gpa": "3.4"},
            {"student_id": "SV010", "name": "Trịnh Văn Sơn", "gender": "Nam",
             "dob": "21/10/2003", "major": "CNTT", "class_name": "CNTT02", "gpa": "3.0"},
        ]

        self._log(f"📋 NẠP DỮ LIỆU MẪU: Đang thêm {len(samples)} sinh viên...")

        for rec in samples:
            sid = rec["student_id"]
            self.data_store[sid] = rec
            self.index_id.insert(sid, rec)
            self.index_name.insert(rec["name"], rec)
            self._log(f"   → Thêm {sid} - {rec['name']} | Index ID: chèn '{sid}' | Index Tên: chèn '{rec['name']}'")

        self._log(f"✅ Hoàn tất nạp {len(samples)} bản ghi. B-Tree bậc 3 đã được xây dựng.")
        self._refresh_table()
        self.statusBar().showMessage(f"Đã nạp {len(samples)} bản ghi mẫu")


def main():
    app = QApplication(sys.argv)

    # Set basic application-wide font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Simple stylesheet - basic look
    app.setStyleSheet("""
        QMainWindow {
            background: #f0f0f0;
        }
        QGroupBox {
            font-weight: bold;
            border: 1px solid #ccc;
            border-radius: 4px;
            margin-top: 8px;
            padding-top: 14px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 4px;
        }
        QTableWidget {
            gridline-color: #ddd;
            alternate-background-color: #f5f5f5;
        }
        QTableWidget::item:selected {
            background-color: #4a90d9;
            color: white;
        }
        QHeaderView::section {
            background-color: #e8e8e8;
            padding: 4px;
            border: 1px solid #ddd;
            font-weight: bold;
        }
        QPushButton {
            padding: 5px 12px;
            border: 1px solid #aaa;
            border-radius: 3px;
            background: #f8f8f8;
        }
        QPushButton:hover {
            background: #e8e8e8;
        }
        QPushButton:pressed {
            background: #d0d0d0;
        }
        QLineEdit, QComboBox {
            padding: 4px;
            border: 1px solid #aaa;
            border-radius: 3px;
        }
        QTextEdit {
            border: 1px solid #ddd;
            background: #fafafa;
        }
    """)

    window = StudentDBMS()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
