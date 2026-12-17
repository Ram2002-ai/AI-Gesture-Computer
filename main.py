
import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from app.dashboard import Dashboard
from utils.startup_check import run_startup_checks


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("AI Gesture Computer")
    app.setStyle("Fusion")

    errors = run_startup_checks()
    if errors:
        QMessageBox.critical(
            None,
            "Startup Error",
            "\n\n".join(errors),
        )
        return 1

    window = Dashboard()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
