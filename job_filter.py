
def filter_jobs(jobs, role, location):

    filtered_jobs = []

    for job in jobs:

        job_title = job["title"].lower()

        job_location = job["location"].lower()

        role_match = role.lower() in job_title

        location_match = location.lower() in job_location

        if role_match and location_match:

            filtered_jobs.append(job)

    return filtered_jobs
