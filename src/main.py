"""
Main
"""

import sys

from PySide6.QtWidgets import QApplication

from src.appbar_register import register_appbar
from src.view import View

from src.runtime import Runtime
from src.build import VERSION


def main():
    print(f'Runnning from: {Runtime.app_dir()}')
    print(f'Debug mode   : {Runtime.DEBUG}')

    app = QApplication(sys.argv)
    view = View(VERSION)
    register_appbar(view)

    view.show()
    sys.exit(app.exec())


if __name__ == "__main__":

    main()
