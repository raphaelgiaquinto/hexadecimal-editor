"""
Hex editor
Open a file and display its content in two editors: hex and plain text
using PyQt6
@author raphael giaquinto
"""
from PyQt6.QtCore import(
    QSize, Qt
)
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QToolBar,
    QTextEdit,
    QSplitter,
    QFileDialog
)
from PyQt6.QtGui import (
    QAction,
    QTextCursor,
    QShortcut,
    QKeySequence
)

app = QApplication([])

# Init window
window = QMainWindow()
window.setWindowTitle("Hex Editor")
window.setFixedSize(QSize(800, 600))

# Init a splitter to split the window in two parts
splitter = QSplitter(Qt.Orientation.Horizontal)

# Init of hex editor
hex_editor = QTextEdit()
hex_editor.setReadOnly(True)

# Init of plain text editor
plain_editor = QTextEdit()
plain_editor.setReadOnly(True)

# Convert a string to hex
def str_to_hex(value: str) -> str | None:
    if value is not None:
        return value.encode().hex(' ', 1)
    return ""

# Convert hex to string. Could trigger errors on bad hex values
def hex_to_str(value: str) -> str | None:
    try:
        if value is not None:
            return bytes.fromhex(value).decode()
        return ""
    except ValueError:
        return None
    except Exception as e:
        print(f"Error on hex_to_str: {e}")
        return None

# Init the action for opening a file
# Triggered when the user clicks on a toolbar action to open a file
def open_file():
    name = QFileDialog.getOpenFileName(window, "Open File")
    if name[0]:
        print(f"existing file: {name[0]}")
        with open(name[0], "r") as file:
            open_file_content = file.read()
            plain_editor.setText(open_file_content)
            hex_editor.setText(str_to_hex(open_file_content))
            window.setWindowTitle(f"Hex Editor - {name[0]}")
            correct_cursor_position()

open_file_action = QAction("Open File", window)
open_file_action.triggered.connect(open_file)

# When hex editor content changes, update the plain text editor
def update_plain_text_editor_on_hex_change():
    plain_editor.setText(hex_to_str(hex_editor.toPlainText()))

# Move the cursor to the right to select next bytes
def move_cursor_right():
    cursor = hex_editor.textCursor()
    cursor.setPosition(cursor.selectionStart() + 3)
    hex_editor.setTextCursor(cursor)
    correct_cursor_position()

# Move the cursor to the left to select previous bytes
def move_cursor_left():
    cursor = hex_editor.textCursor()
    new_pos = max(0, cursor.selectionStart() - 3)
    cursor.setPosition(new_pos)
    hex_editor.setTextCursor(cursor)
    correct_cursor_position()

# Correct the cursor position

def correct_cursor_position():
    cursor = hex_editor.textCursor()
    cursor_pos = cursor.position()
    content = hex_editor.toPlainText()

    if cursor_pos < len(content) and content[cursor_pos] == " ":
        cursor_pos += 1

    cursor_pos = (cursor_pos // 3) * 3

    cursor.setPosition(cursor_pos)
    cursor.setPosition(cursor_pos + 2, QTextCursor.MoveMode.KeepAnchor)

    hex_editor.setTextCursor(cursor)

    print(f"Cursor hex editor position: {cursor.position() // 3}")

# Register key shortcuts to move the cursor
QShortcut(QKeySequence("Right"), hex_editor).activated.connect(move_cursor_right)
QShortcut(QKeySequence("Left"), hex_editor).activated.connect(move_cursor_left)

# Trigger the event when the hex editor content changes to update the plain text editor
hex_editor.textChanged.connect(update_plain_text_editor_on_hex_change)

# Init the toolbar attached to the window, which contains actions
tool_bar = QToolBar("File")
tool_bar.addAction(open_file_action)

# Add widgets to the splitter
splitter.addWidget(hex_editor)
splitter.addWidget(plain_editor)

# Setting up things attached to the window
window.addToolBar(tool_bar)
window.setCentralWidget(splitter)

window.show()

app.exec()