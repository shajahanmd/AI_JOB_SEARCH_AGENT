import os
from pathlib import Path
from typing import Any, Sequence

import requests
from dotenv import load_dotenv

from tools.job_matcher import match_job


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

ADZUNA_SEARCH_URL = "https://api.adzuna.com/v1/api/jobs/in/search/1"
MAX_SEARCHES = 20


class JobSearchError(RuntimeError):
    pass


def _unique_values(values: Sequence[str]) -> list[str]:
    unique = []
    seen = set()
    for value in values:
        normalized = value.strip()
        if normalized and normalized.casefold() not in seen:
            unique.append(normalized)
            seen.add(normalized.casefold())
    return unique


def _display_value(value: Any) -> str:
    if isinstance(value, dict):
        return str(value.get("display_name") or "")
    return str(value or "")


def search_jobs(
    skills: Sequence[str],
    locations: Sequence[str],
    results_per_page: int = 10,
) -> list[dict[str, Any]]:
    normalized_skills = _unique_values(skills)
    normalized_locations = _unique_values(locations)

    if not normalized_skills:
        raise ValueError("Enter at least one skill or job keyword.")
    if not normalized_locations:
        raise ValueError("Enter at least one location.")
    if results_per_page < 1:
        raise ValueError("results_per_page must be a positive number.")
    if len(normalized_skills) * len(normalized_locations) > MAX_SEARCHES:
        raise ValueError(
            f"Search at most {MAX_SEARCHES} skill/location combinations at a time."
        )
    ADZUNA_APP_ID='e6f93065'
    ADZUNA_APP_KEY='052e58c670627446ce370f0e3161cfd6'
    app_id = os.getenv("ADZUNA_APP_ID")

    app_key = os.getenv("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        raise JobSearchError(
            "Adzuna credentials are missing. Add ADZUNA_APP_ID and "
            "ADZUNA_APP_KEY to the project's .env file."
        )

    jobs_by_id: dict[str, dict[str, Any]] = {}
    for location in normalized_locations:
        for skill in normalized_skills:
            try:
                response = requests.get(
                    ADZUNA_SEARCH_URL,
                    params={
                        "app_id": app_id,
                        "app_key": app_key,
                        "results_per_page": results_per_page,
                        "what": skill,
                        "where": location,
                        "content-type": "application/json",
                    },
                    headers={"Accept": "application/json"},
                    timeout=20,
                )
            except requests.RequestException as exc:
                raise JobSearchError(
                    f"Could not connect to Adzuna ({type(exc).__name__})."
                ) from exc

            if not response.ok:
                raise JobSearchError(
                    f"Adzuna returned HTTP {response.status_code}. "
                    "Check the API credentials and access."
                )

            try:
                payload = response.json()
            except ValueError as exc:
                raise JobSearchError("Adzuna returned invalid JSON.") from exc

            if not isinstance(payload, dict) or not isinstance(
                payload.get("results"), list
            ):
                raise JobSearchError("Adzuna returned an unexpected response.")

            for result in payload["results"]:
                if not isinstance(result, dict):
                    continue

                title = str(result.get("title") or "").strip()
                description = str(result.get("description") or "").strip()
                company = _display_value(result.get("company"))
                job_location = _display_value(result.get("location")) or location
                url = str(result.get("redirect_url") or "").strip()
                job_id = str(
                    result.get("id") or url or f"{title}|{company}|{job_location}"
                )
                matched_skills = match_job(
                    f"{title} {description}", normalized_skills
                )[1]

                job = jobs_by_id.get(job_id)
                if job is None:
                    job = {
                        "title": title or "Untitled job",
                        "company": company or "Company not listed",
                        "location": job_location,
                        "url": url,
                        "source": "Adzuna",
                        "created": str(result.get("created") or ""),
                        "matched_skills": [],
                    }
                    jobs_by_id[job_id] = job

                for matched_skill in matched_skills:
                    if matched_skill not in job["matched_skills"]:
                        job["matched_skills"].append(matched_skill)

    jobs = list(jobs_by_id.values())
    for job in jobs:
        job["skill_match_score"] = round(
            len(job["matched_skills"]) / len(normalized_skills) * 100
        )

    jobs.sort(
        key=lambda job: (job["skill_match_score"], job["created"]),
        reverse=True,
    )
    return jobs
