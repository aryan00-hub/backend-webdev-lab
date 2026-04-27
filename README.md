# Backend Webdev Lab

This repo contains a small Flask CRUD-style web app for the backend web development lab.

## Project Structure

- `app.py`: Flask application with all required routes
- `db_create.py`: Creates and seeds the SQLite database
- `templates/`: Jinja2 templates for each route
- `static/`: Shared CSS and image assets
- `requirements.txt`: Python dependencies for the lab app

## Setup

Create the database:

```bash
python3 db_create.py
```

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Run the app:

```bash
python3 app.py
```

Then open:

- `http://127.0.0.1:5000/`

## Required Routes

The app includes the five required routes:

- `/`
- `/login`
- `/logout`
- `/create_message`
- `/create_user`

It also includes an explicit static file route at `/static/<path:filename>`.

## Screenshot

Screenshot of the `/` route:

![Home page screenshot](static/homepage-screenshot.png)
