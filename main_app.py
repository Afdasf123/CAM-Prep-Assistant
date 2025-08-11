

import sys
import numpy as np
import trimesh
import traceback
import json
from functools import partial

from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QDialog,
    QFileDialog, QLabel, QFrame, QTextEdit, QDoubleSpinBox, QListWidget,
    QLineEdit, QComboBox, QListWidgetItem, QMessageBox, QAbstractItemView, QPlainTextEdit,
    QInputDialog
)
from PyQt6.QtGui import QFont, QColor, QPalette
from PyQt6.QtCore import Qt
import pyvista as pv
from pyvistaqt import QtInteractor


class CodeReceiver(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Developer Tools - Code Receiver")
        self.setMinimumSize(800, 600)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Paste the complete new code for 'main_app.py' into the box below."))
        self.code_input = QPlainTextEdit()
        font = QFont("Courier New")
        font.setPointSize(10)
        self.code_input.setFont(font)
        palette = self.code_input.palette()
        palette.setColor(QPalette.ColorRole.Base, QColor("#2B2B2B"))
        palette.setColor(QPalette.ColorRole.Text, QColor("#F8F8F2"))
        self.code_input.setPalette(palette)
        layout.addWidget(self.code_input)
        self.save_button = QPushButton("Save New Code to 'main_app_new.py'")
        self.save_button.clicked.connect(self.save_new_code)
        layout.addWidget(self.save_button)

    def save_new_code(self):
        code_content = self.code_input.toPlainText()
        if not code_content.strip():
            QMessageBox.warning(self, "Empty Code", "The text box is empty.")
            return
        try:
            with open("main_app_new.py", "w", encoding="utf-8") as f:
                f.write(code_content)
            QMessageBox.information(self, "Success",
                                    "New code saved successfully to 'main_app_new.py'.\n\n"
                                    "To complete the update:\n1. Close this application.\n2. Delete the old 'main_app.py'.\n3. Rename 'main_app_new.py' to 'main_app.py'.")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error Saving File",
                                 f"Could not save file.\n\nError: {e}")


class ToolManager(QDialog):
    def __init__(self, tool_library, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ivan's Tool Library")     # changed window title
        self.tool_library = tool_library.copy()
        self.setMinimumSize(600, 400)
        layout = QHBoxLayout(self)
        left_layout = QVBoxLayout()
        self.tool_list_widget = QListWidget()
        self.tool_list_widget.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tool_list_widget.itemClicked.connect(self.display_tool_details)
        left_layout.addWidget(QLabel("Tool Library:"))
        left_layout.addWidget(self.tool_list_widget)
        right_layout = QVBoxLayout()
        self.t_num_input = QLineEdit()
        self.desc_input = QLineEdit()
        self.type_input = QComboBox()
        self.type_input.addItems(['Endmill', 'Ballnose', 'Drill', 'Tap', 'Other'])
        self.dia_input = QDoubleSpinBox()
        self.dia_input.setRange(0, 200)
        self.dia_input.setDecimals(3)
        self.dia_input.setSuffix(" mm")
        self.radius_input = QDoubleSpinBox()
        self.radius_input.setRange(0, 100)
        self.radius_input.setDecimals(3)
        self.radius_input.setSuffix(" mm")
        right_layout.addWidget(QLabel("Tool Number (e.g., T1):"))
        right_layout.addWidget(self.t_num_input)
        right_layout.addWidget(QLabel("Description:"))
        right_layout.addWidget(self.desc_input)
        right_layout.addWidget(QLabel("Tool Type:"))
        right_layout.addWidget(self.type_input)
        right_layout.addWidget(QLabel("Diameter:"))
        right_layout.addWidget(self.dia_input)
        right_layout.addWidget(QLabel("Corner Radius (0 for flat):"))
        right_layout.addWidget(self.radius_input)
        right_layout.addStretch()
        button_layout = QHBoxLayout()
        self.add_button = QPushButton("Add New")
        self.add_button.clicked.connect(self.add_tool)
        self.save_button = QPushButton("Save Tool")
        self.save_button.clicked.connect(self.save_tool)
        self.delete_button = QPushButton("Delete Tool")
        self.delete_button.clicked.connect(self.delete_tool)
        self.close_button = QPushButton("Save & Close")
        self.close_button.clicked.connect(self.accept)
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.delete_button)
        left_layout.addLayout(button_layout)
        right_layout.addWidget(self.close_button)
        layout.addLayout(left_layout, 1)
        layout.addLayout(right_layout, 2)
        self.refresh_tool_list()

    def refresh_tool_list(self):
        self.tool_list_widget.clear()
        sorted_keys = sorted(self.tool_library.keys(), key=lambda t: int(t.replace('T', '')))
        for t_num in sorted_keys:
            item = QListWidgetItem(f"{t_num} - {self.tool_library[t_num]['desc']}")
            item.setData(Qt.ItemDataRole.UserRole, t_num)
            self.tool_list_widget.addItem(item)
        self.clear_fields()

    def display_tool_details(self, item):
        t_num = item.data(Qt.ItemDataRole.UserRole)
        tool = self.tool_library[t_num]
        self.t_num_input.setText(t_num)
        self.desc_input.setText(tool['desc'])
        self.type_input.setCurrentText(tool['type'])
        self.dia_input.setValue(tool['dia'])
        self.radius_input.setValue(tool['radius'])

    def add_tool(self):
        self.tool_list_widget.clearSelection()
        self.clear_fields()
        self.t_num_input.setFocus()

    def save_tool(self):
        t_num = self.t_num_input.text().upper().strip()
        if not t_num.startswith('T') or not t_num[1:].isdigit() or len(t_num) < 2:
            QMessageBox.warning(self, "Invalid Input", "Tool number must be 'T1', 'T2', etc.")
            return
        self.tool_library[t_num] = {'desc': self.desc_input.text(), 'type': self.type_input.currentText(),
                                 'dia': self.dia_input.value(), 'radius': self.radius_input.value()}
        self.refresh_tool_list()

    def delete_tool(self):
        selected_item = self.tool_list_widget.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "No Selection", "Please select a tool to delete.")
            return
        t_num = selected_item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(self, "Confirm Delete", f"Are you sure you want to delete {t_num}?",
                                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                 QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            del self.tool_library[t_num]
            self.refresh_tool_list()

    def clear_fields(self):
        self.t_num_input.clear()
        self.desc_input.clear()
        self.dia_input.setValue(0)
        self.radius_input.setValue(0)
        self.type_input.setCurrentIndex(0)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.tool_library = {}
        self.load_tool_library()
        self.job_data = {"operations": {}}

        self.setWindowTitle('CAM Prep Assistant - v1.0')
        self.setGeometry(50, 50, 1200, 800)
        main_layout = QHBoxLayout(self)

        left_panel_layout = QVBoxLayout()
        left_panel_widget = QWidget()
        left_panel_widget.setLayout(left_panel_layout)
        left_panel_widget.setMinimumWidth(350)
        left_panel_widget.setMaximumWidth(400)

        self.info_label = QLabel('Please load an .STL file to begin.')
        self.load_button = QPushButton('Load .STL File')
        self.dev_tools_button = QPushButton("Developer Tools")
        view_control_label = QLabel("View Controls:")
        bold_font = QFont()
        bold_font.setBold(True)
        bold_font.setPointSize(12)
        view_control_label.setFont(bold_font)
        self.draft_analysis_button = QPushButton('Run Draft Analysis (+Z)')
        self.draft_analysis_button.setEnabled(False)
        self.reset_view_button = QPushButton("Reset View")
        self.reset_view_button.setEnabled(False)
        self.manage_tools_button = QPushButton("Tool Manager")

        op_planner_label = QLabel("Operation Plan:")
        op_planner_label.setFont(bold_font)
        self.op_list_widget = QListWidget()
        self.op_list_widget.itemClicked.connect(self.display_op_details)
        op_buttons_layout = QHBoxLayout()
        self.add_op_button = QPushButton("Add Op")
        self.add_op_button.setEnabled(False)
        self.add_op_button.clicked.connect(self.add_operation)
        self.delete_op_button = QPushButton("Delete Op")
        self.delete_op_button.setEnabled(False)
        self.delete_op_button.clicked.connect(self.delete_operation)
        op_buttons_layout.addWidget(self.add_op_button)
        op_buttons_layout.addWidget(self.delete_op_button)

        save_op_plan_layout = QHBoxLayout()
        self.save_op_plan_button = QPushButton("Save Op Plan")
        self.save_op_plan_button.clicked.connect(self.save_op_to_file)
        save_op_plan_layout.addWidget(self.save_op_plan_button)

        left_panel_layout.addWidget(self.info_label)
        left_panel_layout.addWidget(self.load_button)

        def add_separator():
            sep = QFrame()
            sep.setFrameShape(QFrame.Shape.HLine)
            sep.setFrameShadow(QFrame.Shadow.Sunken)
            left_panel_layout.addWidget(sep)

        add_separator()
        left_panel_layout.addSpacing(5)
        dev_layout = QHBoxLayout()
        dev_layout.addWidget(self.manage_tools_button)
        dev_layout.addWidget(self.dev_tools_button)
        left_panel_layout.addLayout(dev_layout)
        left_panel_layout.addSpacing(5)
        add_separator()
        left_panel_layout.addSpacing(5)
        left_panel_layout.addWidget(op_planner_label)
        left_panel_layout.addWidget(self.op_list_widget)
        left_panel_layout.addLayout(op_buttons_layout)
        left_panel_layout.addLayout(save_op_plan_layout)

        middle_panel_layout = QVBoxLayout()
        middle_panel_widget = QWidget()
        middle_panel_widget.setLayout(middle_panel_layout)
        middle_panel_widget.setMinimumWidth(350)
        middle_panel_widget.setMaximumWidth(400)
        middle_panel_layout.addWidget(view_control_label)
        middle_panel_layout.addWidget(self.draft_analysis_button)
        middle_panel_layout.addWidget(self.reset_view_button)

        stock_label = QLabel("Stock Definition:")
        stock_label.setFont(bold_font)
        self.stock_x_input = QDoubleSpinBox()
        self.stock_x_input.setSuffix(" mm")
        self.stock_x_input.setRange(0, 9999)
        self.stock_x_input.setDecimals(2)
        self.stock_y_input = QDoubleSpinBox()
        self.stock_y_input.setSuffix(" mm")
        self.stock_y_input.setRange(0, 9999)
        self.stock_y_input.setDecimals(2)
        self.stock_z_input = QDoubleSpinBox()
        self.stock_z_input.setSuffix(" mm")
        self.stock_z_input.setRange(0, 9999)
        self.stock_z_input.setDecimals(2)
        self.auto_stock_button = QPushButton("Auto-Calculate Stock")
        self.auto_stock_button.setEnabled(False)
        self.update_stock_button = QPushButton("Update Stock View")
        self.update_stock_button.setEnabled(False)
        middle_panel_layout.addSpacing(5)
        sep_mid1 = QFrame()
        sep_mid1.setFrameShape(QFrame.Shape.HLine)
        middle_panel_layout.addWidget(sep_mid1)
        middle_panel_layout.addSpacing(5)
        middle_panel_layout.addWidget(stock_label)
        middle_panel_layout.addWidget(QLabel("Stock X:"))
        middle_panel_layout.addWidget(self.stock_x_input)
        middle_panel_layout.addWidget(QLabel("Stock Y:"))
        middle_panel_layout.addWidget(self.stock_y_input)
        middle_panel_layout.addWidget(QLabel("Stock Z:"))
        middle_panel_layout.addWidget(self.stock_z_input)
        stock_buttons_layout = QHBoxLayout()
        stock_buttons_layout.addWidget(self.auto_stock_button)
        stock_buttons_layout.addWidget(self.update_stock_button)
        middle_panel_layout.addLayout(stock_buttons_layout)

        self.analysis_title_label = QLabel('Part Analysis:')
        self.analysis_title_label.setFont(bold_font)
        self.x_dim_label = QLabel('X: -')
        self.y_dim_label = QLabel('Y: -')
        self.z_dim_label = QLabel('Z: -')
