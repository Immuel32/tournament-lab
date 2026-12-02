import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tournament.cli import TournamentCLI
from tournament.storage import StorageManager


class TestTournamentCLI(unittest.TestCase):
    """CLI workflow tests isolated from committed data files."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_path = Path(self.temp_dir.name) / "tournament.json"
        self.storage_patcher = patch(
            "tournament.cli.StorageManager",
            return_value=StorageManager(self.storage_path),
        )
        self.storage_patcher.start()
        self.addCleanup(self.storage_patcher.stop)
        self.addCleanup(self.temp_dir.cleanup)

    def make_cli(self):
        app = TournamentCLI()
        # Ensure no state leaks if construction behavior changes.
        app.storage = StorageManager(self.storage_path)
        app.team_manager.teams = []
        app.fixtures = []
        return app

    def run_command(self, app, method_name, inputs):
        output = io.StringIO()
        with patch("builtins.input", side_effect=list(inputs)):
            with redirect_stdout(output):
                getattr(app, method_name)()
        return output.getvalue()

    def register_four_teams(self, app):
        output = self.run_command(
            app,
            "register_teams",
            ["4", "Falcons", "Tigers", "Wolves", "Dragons"],
        )
        return output

    def test_run_exit_saves_and_stops(self):
        app = self.make_cli()
        with patch("builtins.input", side_effect=["10"]):
            with redirect_stdout(io.StringIO()) as output:
                app.run()

        text = output.getvalue()
        self.assertIn("Welcome to TournamentLab!", text)
        self.assertIn("Tournament saved. Goodbye!", text)
        self.assertTrue(self.storage_path.exists())
        saved = StorageManager(self.storage_path).load()
        self.assertEqual(saved, {"teams": [], "fixtures": []})

    def test_register_teams_saves_valid_team_list(self):
        app = self.make_cli()
        output = self.register_four_teams(app)

        self.assertIn("Team registration completed successfully.", output)
        self.assertEqual(
            app.team_manager.get_teams(),
            ["Falcons", "Tigers", "Wolves", "Dragons"],
        )
        saved = StorageManager(self.storage_path).load()
        self.assertEqual(saved["teams"], ["Falcons", "Tigers", "Wolves", "Dragons"])
        self.assertEqual(saved["fixtures"], [])

    def test_generate_and_list_fixtures(self):
        app = self.make_cli()
        self.register_four_teams(app)

        generate_output = self.run_command(app, "generate_fixtures", [])
        list_output = self.run_command(app, "list_fixtures", [])

        self.assertIn("Successfully generated 6 fixtures.", generate_output)
        self.assertEqual(len(app.fixtures), 6)
        self.assertIn("ID: 1 | Falcons vs Tigers | Pending", list_output)
        self.assertIn("ID: 6 | Wolves vs Dragons | Pending", list_output)

    def test_enter_result_records_fixture_and_saves(self):
        app = self.make_cli()
        self.register_four_teams(app)
        self.run_command(app, "generate_fixtures", [])

        output = self.run_command(app, "enter_result", ["1", "3", "1"])

        self.assertIn("Match result recorded successfully.", output)
        self.assertEqual(app.fixtures[0]["status"], "played")
        self.assertEqual(app.fixtures[0]["home_score"], 3)
        self.assertEqual(app.fixtures[0]["away_score"], 1)
        saved = StorageManager(self.storage_path).load()
        self.assertEqual(saved["fixtures"][0]["status"], "played")
        self.assertEqual(saved["fixtures"][0]["home_score"], 3)
        self.assertEqual(saved["fixtures"][0]["away_score"], 1)

    def test_enter_result_invalid_score_does_not_change_fixture(self):
        app = self.make_cli()
        self.register_four_teams(app)
        self.run_command(app, "generate_fixtures", [])

        output = self.run_command(app, "enter_result", ["1", "-1", "2"])

        self.assertIn("Error: Scores cannot be negative.", output)
        self.assertEqual(app.fixtures[0]["status"], "pending")
        self.assertIsNone(app.fixtures[0]["home_score"])
        self.assertIsNone(app.fixtures[0]["away_score"])

    def test_show_standings_displays_calculated_table(self):
        app = self.make_cli()
        self.register_four_teams(app)
        self.run_command(app, "generate_fixtures", [])
        self.run_command(app, "enter_result", ["1", "2", "0"])

        output = self.run_command(app, "show_standings", [])

        self.assertIn("--- Tournament Standings ---", output)
        self.assertIn("Team", output)
        self.assertIn("Pts", output)
        self.assertIn("Falcons", output)
        self.assertIn("Tigers", output)
        # Falcons beat Tigers 2-0: Falcons get 3 points, Tigers get 0.
        self.assertRegex(output, r"Falcons\s+1\s+1\s+0\s+0\s+2\s+0\s+2\s+3")
        self.assertRegex(output, r"Tigers\s+1\s+0\s+0\s+1\s+0\s+2\s+-2\s+0")

    def test_simulate_match_is_reproducible_and_persists(self):
        app = self.make_cli()
        self.register_four_teams(app)
        self.run_command(app, "generate_fixtures", [])

        output = self.run_command(app, "simulate_match", ["1", "42"])

        self.assertIn("Simulation result:", output)
        self.assertEqual(app.fixtures[0]["status"], "played")
        self.assertIsInstance(app.fixtures[0]["home_score"], int)
        self.assertIsInstance(app.fixtures[0]["away_score"], int)
        self.assertGreaterEqual(app.fixtures[0]["home_score"], 0)
        self.assertGreaterEqual(app.fixtures[0]["away_score"], 0)
        self.assertEqual(app.fixtures[0]["home_score"], 5)
        self.assertEqual(app.fixtures[0]["away_score"], 0)
        saved = StorageManager(self.storage_path).load()
        self.assertEqual(saved["fixtures"][0]["home_score"], 5)
        self.assertEqual(saved["fixtures"][0]["away_score"], 0)


if __name__ == "__main__":
    unittest.main()
