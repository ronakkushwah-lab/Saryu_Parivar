# Saryu Parivar Web App

Community web portal for **सरयूपारीण ब्राह्मण परिवार (Saryu Parivar)** — a digital space for members to stay connected through matrimonial profiles, a family directory, community newspaper, job posts, and member onboarding.

## Project intention

This app helps the community:

- Browse and manage **matrimonial** biodata
- Search members in the **directory** (village, tehsil, district)
- Read the society **newspaper / e-paper** and submit article requests
- Share and apply to **job** openings
- **Onboard** new members with invite links
- Maintain both an **account profile** (photo, address) and a separate **matrimonial profile**

Built with **Django 5**, designed for local development and simple team sharing via this repository.

## Requirements

- Python **3.10+** (3.11/3.12 recommended)
- `pip` and `venv`
- Windows, macOS, or Linux

## Quick start (after downloading the ZIP)

1. **Unzip** the project and open a terminal in the project folder  
   (the folder that contains `manage.py`).

2. **Create and activate a virtual environment**

   ```bash
   # Windows (PowerShell)
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

   # macOS / Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Create local environment file**  
   Copy the sample below into a file named `pod.env` in the project root  
   (this file is for local use and should not be committed with real secrets):

   ```env
   ENV=Local
   SECRET_KEY=django-insecure-change-me-for-local-dev
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0,testserver
   AWS_ACCESS_KEY=
   AWS_SECRET_ACCESS_KEY=
   AWS_STORAGE_BUCKET_NAME=saryu-parivar-storage
   AWS_S3_REGION_NAME=ap-south-1
   ```

5. **Run database migrations**

   ```bash
   python manage.py migrate
   ```

6. **(Optional) Create an admin user**

   ```bash
   python manage.py createsuperuser
   ```

7. **Start the server**

   ```bash
   python manage.py runserver 127.0.0.1:8000
   ```

8. Open the app:

   - Home / portal: http://127.0.0.1:8000/
   - Admin: http://127.0.0.1:8000/admin/

## Login notes

- Members sign in with **phone number + OTP**.
- In local/dev mode, the OTP is printed in the **terminal console** where `runserver` is running (check that window after requesting OTP).

## Main routes

| Area | URL path |
|------|----------|
| Public / login | `/` |
| Dashboard home | `/dashboard/` |
| Matrimonial | `/dashboard/matrimonial/` |
| My matrimonial biodata | `/dashboard/my_profile/` |
| Edit account profile (photo, address) | `/account/` |
| Directory | `/dashboard/directory/` |
| Newspaper | `/dashboard/newspaper/` |
| Jobs | `/dashboard/jobs/` |
| Onboarding invites | `/dashboard/onboarding/` |

## Project structure (high level)

```
Saryu_Pariwar_Web_App/
├── administration/          # Auth, users, account/profile completion
├── dashboard/               # Member portal pages (matrimonial, directory, etc.)
├── Saryupari_Brahmin_Project/  # Django settings & URLs
├── static/                  # CSS / JS / images
├── media/                   # Uploaded files (local; usually not in ZIP/git)
├── manage.py
├── requirements.txt
└── pod.env                  # Local env (create this yourself)
```

## Team / GitHub

Repository: https://github.com/yashsharma-7737/SaryuParivar

If you cloned with Git instead of ZIP:

```bash
git clone https://github.com/yashsharma-7737/SaryuParivar.git
cd SaryuParivar
```

Then follow the same steps from **Create and activate a virtual environment**.

## Notes

- `db.sqlite3`, `.venv`, `media/`, and local env files are ignored for clean sharing.
- After first run, upload profile photos and matrimonial images through the UI as needed.
- For production, set a strong `SECRET_KEY`, turn `DEBUG=False`, and configure real `ALLOWED_HOSTS` / storage.
