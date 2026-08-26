import os
import unittest
import tempfile
import pandas as pd
from datetime import datetime, timedelta
from database import DatabaseManager

class TestDatabaseManager(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_tasks.db")
        self.db = DatabaseManager(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_initialization_defaults(self):
        users = self.db.get_users()
        self.assertIn("Alex", users)
        self.assertIn("Jordan", users)
        self.assertIn("Sam", users)

        presets = self.db.get_preset_tasks()
        self.assertIn("Project Alpha", presets)
        self.assertIn("Maintenance", presets)

        threshold = self.db.get_setting("compliance_threshold")
        self.assertEqual(threshold, "7.5")

    def test_user_management(self):
        self.assertTrue(self.db.add_user("Commander Spock"))
        self.assertIn("Commander Spock", self.db.get_users())
        # Adding duplicate should return False
        self.assertFalse(self.db.add_user("Commander Spock"))

        self.db.delete_user("Commander Spock")
        self.assertNotIn("Commander Spock", self.db.get_users())

    def test_preset_task_management(self):
        self.assertTrue(self.db.add_preset_task("Warp Drive Tuning"))
        self.assertIn("Warp Drive Tuning", self.db.get_preset_tasks())
        # Adding duplicate should return False
        self.assertFalse(self.db.add_preset_task("Warp Drive Tuning"))

        self.db.delete_preset_task("Warp Drive Tuning")
        self.assertNotIn("Warp Drive Tuning", self.db.get_preset_tasks())

    def test_add_and_get_entry(self):
        date_str = "2026-04-01"
        self.db.add_entry(date_str, "Alex", "Project Alpha", "Calibrate Sensors", 8.0)
        entries = self.db.get_all_entries()
        self.assertEqual(len(entries), 1)

        entry_id, date, user, project, task, hours = entries[0]
        self.assertEqual(date, date_str)
        self.assertEqual(user, "Alex")
        self.assertEqual(project, "Project Alpha")
        self.assertEqual(task, "Calibrate Sensors")
        self.assertEqual(hours, 8.0)

    def test_add_entry_validation(self):
        # Invalid user name
        with self.assertRaises(ValueError):
            self.db.add_entry("2026-04-01", "", "Project Alpha", "Task", 8.0)

        # Invalid project name
        with self.assertRaises(ValueError):
            self.db.add_entry("2026-04-01", "Alex", "   ", "Task", 8.0)

        # Non-positive hours
        with self.assertRaises(ValueError):
            self.db.add_entry("2026-04-01", "Alex", "Project Alpha", "Task", -2.5)

        # Invalid numeric hours
        with self.assertRaises(ValueError):
            self.db.add_entry("2026-04-01", "Alex", "Project Alpha", "Task", "invalid")

        # Invalid date format
        with self.assertRaises(ValueError):
            self.db.add_entry("01-04-2026", "Alex", "Project Alpha", "Task", 5.0)

    def test_delete_entry(self):
        date_str = "2026-04-01"
        self.db.add_entry(date_str, "Alex", "Project Alpha", "Task 1", 4.0)
        entries = self.db.get_all_entries()
        self.assertEqual(len(entries), 1)

        entry_id = entries[0][0]
        self.db.delete_entry(entry_id)
        self.assertEqual(len(self.db.get_all_entries()), 0)

    def test_daily_totals_and_logs_for_user(self):
        self.db.add_entry("2026-04-01", "Alex", "Project Alpha", "Task 1", 3.5)
        self.db.add_entry("2026-04-01", "Alex", "Project Beta", "Task 2", 4.5)
        self.db.add_entry("2026-04-02", "Alex", "Project Alpha", "Task 3", 8.0)
        self.db.add_entry("2026-04-01", "Jordan", "Project Alpha", "Task 4", 5.0)

        daily_totals = self.db.get_daily_totals_for_user("Alex", 2026, 4)
        self.assertEqual(daily_totals.get("2026-04-01"), 8.0)
        self.assertEqual(daily_totals.get("2026-04-02"), 8.0)

        logs = self.db.get_daily_logs_for_user("Alex", "2026-04-01")
        self.assertEqual(len(logs), 2)
        self.assertEqual(logs[0][0], "Project Alpha")
        self.assertEqual(logs[1][0], "Project Beta")

    def test_stats_queries(self):
        self.db.add_entry("2026-04-01", "Alex", "Project Alpha", "Task 1", 5.0)
        self.db.add_entry("2026-04-01", "Jordan", "Project Beta", "Task 2", 3.0)

        all_stats = self.db.get_all_time_stats()
        stats_dict = dict(all_stats)
        self.assertEqual(stats_dict.get("Project Alpha"), 5.0)
        self.assertEqual(stats_dict.get("Project Beta"), 3.0)

        weeks = self.db.get_available_weeks()
        self.assertTrue(isinstance(weeks, list))

    def test_csv_export_and_import(self):
        csv_path = os.path.join(self.temp_dir.name, "export_test.csv")
        self.db.add_entry("2026-04-01", "Alex", "Project Alpha", "Task 1", 6.0)

        # Export
        self.assertTrue(self.db.export_to_csv(csv_path))
        self.assertTrue(os.path.exists(csv_path))

        # Modify database and verify import restores data
        self.db.delete_entry(self.db.get_all_entries()[0][0])
        self.assertEqual(len(self.db.get_all_entries()), 0)

        self.assertTrue(self.db.import_from_csv(csv_path))
        entries = self.db.get_all_entries()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0][2], "Alex")
        self.assertEqual(entries[0][3], "Project Alpha")

    def test_settings(self):
        self.db.save_setting("test_key", "test_value")
        self.assertEqual(self.db.get_setting("test_key"), "test_value")
        self.assertEqual(self.db.get_setting("non_existent", "default"), "default")

if __name__ == "__main__":
    unittest.main()
