
def match_job(job_description, candidate_skills):

    matched_skills = []

    for skill in candidate_skills:

        if skill.lower() in job_description.lower():

            matched_skills.append(skill)

    if len(candidate_skills) == 0:
        return 0, []

    score = (
        len(matched_skills) / len(candidate_skills)
    ) * 100

    return score, matched_skills
