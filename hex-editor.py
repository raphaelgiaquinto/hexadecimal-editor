"""
Hex editor
Open a file and display its content in two editors: hex and plain text
using PyQt6
@author raphael giaquinto
"""
from PyQt6.QtCore import(
    QSize, Qt, QEvent, QObject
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
    QKeySequence,
    QPalette,
    QColor
)

# Setting up colors, cool colors !
palette = QPalette()
palette.setColor(QPalette.ColorRole.Window, QColor(30, 30, 30))
palette.setColor(QPalette.ColorRole.Text, QColor(255, 255, 255))
palette.setColor(QPalette.ColorRole.Base, QColor(53, 53, 53))
palette.setColor(palette.ColorRole.Button, QColor(30, 30, 30))
palette.setColor(palette.ColorRole.ButtonText, QColor(255, 255, 255))
palette.setColor(QPalette.ColorRole.Highlight, QColor(255, 255, 255))
palette.setColor(QPalette.ColorRole.HighlightedText, QColor(0, 0, 255))

app = QApplication([])

app.setPalette(palette)

authorized_hex_values = "abcdef0123456789"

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

file_loaded = False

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
    global file_loaded
    name = QFileDialog.getOpenFileName(window, "Open File")
    if name[0]:
        print(f"existing file: {name[0]}")
        with open(name[0], "r") as file:
            open_file_content = file.read()
            plain_editor.setText(open_file_content)
            hex_editor.setText(str_to_hex(open_file_content).upper())
            window.setWindowTitle(f"Hex Editor - {name[0]}")
            file_loaded = True
            correct_hex_cursor_position()

open_file_action = QAction("Open File", window)
open_file_action.triggered.connect(open_file)

# Init the action for saving a file
# Triggered when the user clicks on a toolbar action to save a file
def save_file():
    name = QFileDialog.getSaveFileName(window, "Save File")
    if name[0]:
        print(f"saving file: {name[0]}")
        with open(name[0], "w") as file:
            file.write(plain_editor.toPlainText())

save_file_action = QAction("Save File", window)
save_file_action.triggered.connect(save_file)

# When hex editor content changes, update the plain text editor
def update_plain_text_editor_on_hex_change():
    global file_loaded
    if not file_loaded:
        return
    plain_editor.setText(hex_to_str(hex_editor.toPlainText()))

def move_hex_cursor_right():
    global file_loaded
    if not file_loaded:
        return
    global selected_byte_cursor
    selected_byte_cursor = 0
    cursor = hex_editor.textCursor()
    cursor.setPosition(cursor.selectionStart() + 3)
    hex_editor.setTextCursor(cursor)
    correct_hex_cursor_position()

def move_hex_cursor_left():
    global file_loaded
    if not file_loaded:
        return
    global selected_byte_cursor
    selected_byte_cursor = 0
    cursor = hex_editor.textCursor()
    new_pos = max(0, cursor.selectionStart() - 3)
    cursor.setPosition(new_pos)
    hex_editor.setTextCursor(cursor)
    correct_hex_cursor_position()

def get_cursor_hex_position_on_bytes():
    global file_loaded
    if not file_loaded:
        return
    cursor = hex_editor.textCursor()
    return (cursor.position() // 3) * 3

def set_hex_cursor_position_with_anchor(position):
    global file_loaded
    if not file_loaded:
        return
    cursor = hex_editor.textCursor()
    cursor.setPosition(position)
    cursor.setPosition(position + 2, QTextCursor.MoveMode.KeepAnchor)
    hex_editor.setTextCursor(cursor)

def correct_hex_cursor_position():
    global file_loaded
    if not file_loaded:
        return
    cursor = hex_editor.textCursor()
    position = cursor.position()
    content = hex_editor.toPlainText()

    if position < len(content) and content[position] == " ":
        position += 1

    position = get_cursor_hex_position_on_bytes()
    set_hex_cursor_position_with_anchor(position)

# Register key shortcuts to move the cursor
QShortcut(QKeySequence("Right"), hex_editor).activated.connect(move_hex_cursor_right)
QShortcut(QKeySequence("Left"), hex_editor).activated.connect(move_hex_cursor_left)

def replace_hex_content_at(position, new_value):
    hex_list = list(hex_editor.toPlainText())
    hex_list[position] = new_value
    hex_editor.setText("".join(hex_list).upper())

# global cursor for selected bytes
selected_byte_cursor = 0

# Setting up a key event filter on hex editor
# to handle key press events for updating hex editor content
def key_press_event_filter(_, event):
    global file_loaded
    if not file_loaded:
        return False
    if event.type() == QEvent.Type.KeyPress:
        if event.text() != "" and event.text() in authorized_hex_values:
            global selected_byte_cursor
            if selected_byte_cursor > 1:
                selected_byte_cursor = 0
            position = get_cursor_hex_position_on_bytes() + selected_byte_cursor
            replace_hex_content_at(position, event.text())
            set_hex_cursor_position_with_anchor(position)
            selected_byte_cursor += 1
    return False

key_filter = QObject()
key_filter.eventFilter = key_press_event_filter
hex_editor.installEventFilter(key_filter)

# Trigger the event when the hex editor content changes to update the plain text editor
hex_editor.textChanged.connect(update_plain_text_editor_on_hex_change)

# Init the toolbar attached to the window, which contains actions
tool_bar = QToolBar("Files")
tool_bar.addAction(open_file_action)
tool_bar.addAction(save_file_action)

# Add widgets to the splitter
splitter.addWidget(hex_editor)
splitter.addWidget(plain_editor)

# Setting up things attached to the window
window.addToolBar(tool_bar)
window.setCentralWidget(splitter)

window.show()

app.exec()