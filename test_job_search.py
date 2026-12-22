import os
import unittest
from unittest.mock import Mock, patch

from tools.job_search import JobSearchError, search_jobs


class SearchJobsTests(unittest.TestCase):
    @patch.dict(os.environ, {"ADZUNA_APP_ID": "test-id", "ADZUNA_APP_KEY": "test-key"})
    @patch("tools.job_search.requests.get")
    def test_searches_each_skill_and_deduplicates_listings(self, mock_get):
        response = Mock()
        response.ok = True
        response.json.return_value = {
            "results": [
                {
                    "id": "123",
                    "title": "Data Scientist",
                    "company": {"display_name": "Example Co"},
                    "location": {"display_name": "Hyderabad"},
                    "description": "Python and SQL experience required",
                    "redirect_url": "https://example.test/jobs/123",
                    "created": "2026-12-01T10:00:00Z",
                }
            ]
        }
        mock_get.return_value = response

        jobs = search_jobs(["Python", "SQL"], ["Hyderabad"])

        self.assertEqual(mock_get.call_count, 2)
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["matched_skills"], ["Python", "SQL"])
        self.assertEqual(jobs[0]["skill_match_score"], 100)
        self.assertEqual(jobs[0]["location"], "Hyderabad")

    @patch.dict(os.environ, {}, clear=True)
    def test_missing_credentials_raise_actionable_error(self):
        with self.assertRaisesRegex(JobSearchError, "ADZUNA_APP_ID"):
            search_jobs(["Python"], ["Hyderabad"])

    @patch.dict(os.environ, {"ADZUNA_APP_ID": "test-id", "ADZUNA_APP_KEY": "test-key"})
    @patch("tools.job_search.requests.get")
    def test_http_errors_do_not_expose_credentials(self, mock_get):
        response = Mock()
        response.ok = False
        response.status_code = 401
        mock_get.return_value = response

        with self.assertRaisesRegex(JobSearchError, "HTTP 401"):
            search_jobs(["Python"], ["Hyderabad"])


if __name__ == "__main__":
    unittest.main()