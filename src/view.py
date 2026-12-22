"""
Application view.
"""

from PySide6.QtCore import QPoint
from PySide6.QtCore import Qt
from PySide6.QtCore import QSize
from PySide6.QtCore import QTimer
from PySide6.QtGui import QAction
from PySide6.QtGui import QGuiApplication
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QMenu
from PySide6.QtWidgets import QPushButton
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QWidget

from src.appbar_register import register_appbar
from src.appbar_register import unregister_appbar
from src.run_command import launch
from src.runtime import Runtime
from src.config_reader import ConfigReader


class View(QWidget):

    FRAME_PADDING = 8
    BUTTON_SPACING = 8
    BUTTON_SIZE = 40
    ICON_SIZE = 32
    MENU_EDGE_OVERLAP = 2

    _UPDATE_INTERVAL = 1000


    def __init__(self, version):
        super().__init__()
        self._screens = []
        self._config_reader = ConfigReader()
        self._version = version
        self.setWindowTitle('Dock Sidebar')
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.Tool)
        self._setup_ui()
        self.adjustSize()

        self._update_screens()

        self._update_timer = QTimer(self)
        self._update_timer.timeout.connect(self._on_update_timer)
        self._update_timer.start(self._UPDATE_INTERVAL)

        # Update GUI on init
        QTimer.singleShot(0, self._on_update_timer)

    ###########
    # Private #
    ###########

    def _setup_ui(self):
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(*(self.FRAME_PADDING,) * 4)
        self._layout.setSpacing(self.BUTTON_SPACING)
        # Add dummy button for Window width, set heigh to 0 so we don't see the button
        # The button will be one after the first GUI update
        button = QPushButton()
        button.setFixedSize(self.BUTTON_SIZE, 0)
        self._layout.addWidget(button)

    def _update_screens(self):
        screens = []
        for index, screen in enumerate(QGuiApplication.screens()):
            screens.append({
                "id": index,
                "name": screen.name(),
                "width": screen.size().width(),
                "height": screen.size().height(),
            })
        # Check for changes
        if self._screens != screens:
            self._screens = screens
            return True
        return False

    def _load_icon(self, filename):
        icon_filename = Runtime.get_icon_path(filename)
        return QIcon(icon_filename)

    def _on_button_click(self, item, button):
        if 'command' in item:
            launch(item['command'])
        if 'items' in item:
            self._show_menu(item, button)

    def _show_menu(self, item, button):
        menu = QMenu(self)
        self._build_menu(menu, item['items'])
        menu.adjustSize()
        menu.setFixedWidth(menu.sizeHint().width() + 20)
        x = self.mapToGlobal(QPoint(self.width(), 0)).x() - self.MENU_EDGE_OVERLAP
        y = button.mapToGlobal(QPoint(0, 0)).y()
        menu.exec(QPoint(x, y))

    def _build_menu(self, menu, items):
        for item in items:
            if 'items' in item:
                submenu = QMenu(item['name'], self)
                submenu.setIcon(self._load_icon(item.get('icon')))
                self._build_menu(submenu, item['items'])
                submenu.adjustSize()
                submenu.setFixedWidth(submenu.sizeHint().width())
                menu.addMenu(submenu)
            else:
                action = QAction(self._load_icon(item.get('icon')), item['name'], self)
                action.triggered.connect(
                    lambda checked=False, command=item['command']: launch(command)
                )
                menu.addAction(action)

    def _update_launchers(self, launchers):
        while self._layout.count():
            item = self._layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        for item in launchers:
            button = QPushButton()
            button.setFixedSize(self.BUTTON_SIZE, self.BUTTON_SIZE)
            button.setToolTip(item['name'])
            button.setIcon(self._load_icon(item.get('icon')))
            button.setIconSize(QSize(self.ICON_SIZE, self.ICON_SIZE))
            button.clicked.connect(
                lambda checked=False, item=item, button=button: self._on_button_click(item, button)
            )
            self._layout.addWidget(button)
        self._layout.addStretch()
        exit_button = QPushButton()
        exit_button.setStyleSheet('QPushButton { border-radius: 20px; }')
        exit_button.setFixedSize(self.BUTTON_SIZE, self.BUTTON_SIZE)
        exit_button.setToolTip('Close laucher')
        exit_button.setIcon(self._load_icon('exit.png'))
        exit_button.setIconSize(QSize(self.ICON_SIZE * 0.9, self.ICON_SIZE * 0.9))
        exit_button.clicked.connect(QApplication.instance().quit)
        self._layout.addWidget(exit_button)
        label = QLabel(self._version)
        self._layout.addWidget(label, alignment=Qt.AlignCenter)

    def _on_update_timer(self):
        if self._config_reader.check_for_changes():
            try:
                self.setStyleSheet(self._config_reader.get_style_sheet())
                self._update_launchers(self._config_reader.get_launchers())
            except Exception as e:
                if Runtime.DEBUG:
                    print('Error updating GUI:', e)
        if self._update_screens():
            unregister_appbar(self)
            register_appbar(self)

    #############
    # Overrides #
    #############

    def enterEvent(self, event):    # pylint: disable=invalid-name
        self.window().activateWindow()
        self.window().raise_()
        super().enterEvent(event)

    def closeEvent(self, event):    # pylint: disable=invalid-name
        unregister_appbar(self)
        super().closeEvent(event)


if __name__ == '__main__':

    from src.main import main

    main()
