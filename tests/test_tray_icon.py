import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

from adguardvpn_tray import constants
from adguardvpn_tray.models.types import CliResult
from adguardvpn_tray.ui.tray_icon import TrayIcon


class SlowConnectTests(unittest.TestCase):
    def test_status_timeout_outlasts_the_connect_command(self):
        # Otherwise a slow connect shows a false error and re-enables Connect while it's still running.
        self.assertGreater(constants.OPTIMISTIC_STATE_TIMEOUT_S, constants.TIMEOUT_CONNECT_S)

    def test_timed_out_connect_says_so(self):
        tray = mock.Mock(_pending_connect_reason="manual")
        TrayIcon._on_connect_result(tray, CliResult(stdout="partial", stderr="", returncode=-1, timed_out=True))
        tray._record_error.assert_called_once_with("connect_failed", "Timed out trying to connect.")
        self.assertIsNone(tray._optimistic)


if __name__ == "__main__":
    unittest.main()
