import os
import unittest
from unittest.mock import MagicMock, patch

from src import reset_demo


class TestResetDemo(unittest.TestCase):
    def test_runs_reset_then_seed_in_one_transaction(self):
        conn = MagicMock()
        conn.execute.return_value.fetchone.return_value = (8,)
        session = MagicMock()
        session.__enter__.return_value = conn
        with patch("src.reset_demo.database._connect", return_value=session), patch("builtins.print"):
            reset_demo.main()
        scripts = [call.args[0] for call in conn.execute.call_args_list[:2]]
        for script, name in zip(scripts, ("reset_demo.sql", "seed.sql")):
            with open(os.path.join(reset_demo.ROOT, "db", name), encoding="utf-8") as handle:
                self.assertEqual(script, handle.read())
        session.__enter__.assert_called_once()


if __name__ == "__main__":
    unittest.main()
