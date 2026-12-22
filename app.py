
import streamlit as st

from tools.job_search import JobSearchError, search_jobs


st.set_page_config(
    page_title="AI Job Search Agent",
    page_icon="💼",
    layout="wide"
)

st.title("AI Job Search Assistant")

st.write("Find live job openings by skill and location.")

with st.form("job_search_form"):
    skills_input = st.text_input(
        "Skills or job keywords",
        placeholder="Python, SQL, Generative AI",
    )
    locations_input = st.text_input(
        "Locations",
        placeholder="Hyderabad, Bangalore",
    )
    submitted = st.form_submit_button("Search live jobs")

if submitted:
    skills = [value.strip() for value in skills_input.split(",") if value.strip()]
    locations = [
        value.strip() for value in locations_input.split(",") if value.strip()
    ]

    try:
        jobs = search_jobs(skills, locations)
    except (ValueError, JobSearchError) as exc:
        st.error(str(exc))
    else:
        if not jobs:
            st.info("No matching job listings were found for those skills and locations.")
        else:
            st.caption(f"{len(jobs)} listings found via Adzuna")

            for job in jobs:
                with st.container(border=True):
                    st.subheader(job["title"])
                    st.write(f'{job["company"]} · {job["location"]}')

                    if job["matched_skills"]:
                        st.caption(
                            f'Matched skills: {", ".join(job["matched_skills"])} '
                            f'({job["skill_match_score"]}% match)'
                        )
                    else:
                        st.caption("Skill match not visible in the returned description snippet.")

                    if job["created"]:
                        st.caption(f'Posted: {job["created"]}')
                    if job["url"]:
                        st.link_button("View and apply", job["url"])
