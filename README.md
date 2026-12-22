# AI Job Search Assistant

Search live Adzuna job listings by skills and locations.

## Setup

1. Install the project requirements:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and add your Adzuna app ID and key. Keep `.env`
   private; it is ignored by Git.
3. Start the app from this directory:

   ```powershell
   streamlit run app.py
   ```

Enter comma-separated skills and locations. The app searches India listings for
each skill/location combination and displays the actual posting link, company,
location, and visible skill matches. A search is limited to 20 combinations.