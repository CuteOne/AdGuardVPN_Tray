import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"

FAKE_CLI = """#!/bin/sh
echo "open link in browser"
read choice
echo "https://example.com/login"
exec sleep 30
"""

# Closes the dialog at the given moment, then drops it the way the tray does.
SCRIPT = """
import sys
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from adguardvpn_tray.ui import login_dialog

login_dialog.QDesktopServices = type("NoBrowser", (), {"openUrl": staticmethod(lambda url: None)})
app = QApplication([])
dialogs = [login_dialog.LoginDialog(sys.argv[1])]
how, when = sys.argv[2], sys.argv[3]
dialogs[0].finished.connect(lambda _result: (dialogs.clear(), QTimer.singleShot(200, app.quit)))
dialogs[0].show()
close = lambda *_args: getattr(dialogs[0], how)()
if when == "url":
    dialogs[0]._service.url_ready.connect(lambda _url: QTimer.singleShot(0, close))
else:
    QTimer.singleShot(0, close)
app.exec()
print("clean exit")
"""


class LoginDialogCloseTests(unittest.TestCase):
    def test_closing_mid_login_does_not_crash(self):
        # In a subprocess because the failure is Qt aborting the whole process.
        with tempfile.TemporaryDirectory() as tmp:
            cli = pathlib.Path(tmp) / "adguardvpn-cli"
            cli.write_text(FAKE_CLI)
            cli.chmod(0o755)
            env = {**os.environ, "PYTHONPATH": str(SRC), "QT_QPA_PLATFORM": "offscreen", "XDG_DATA_HOME": tmp}
            for how in ("reject", "close"):
                for when in ("start", "url"):
                    with self.subTest(how=how, when=when):
                        proc = subprocess.run(
                            [sys.executable, "-c", SCRIPT, str(cli), how, when],
                            env=env, capture_output=True, text=True, timeout=20,
                        )
                        self.assertEqual((proc.returncode, proc.stdout.strip()), (0, "clean exit"), proc.stderr)


if __name__ == "__main__":
    unittest.main()
