
# Car Rental Backend

Backend API for a Car Rental system built with Django.



## Installation

Install car-rental-backend

#### Requirements
Make sure you have:

Python 3.10+

Pipenv (or virtualenv/venv)

Git

#### Clone the Project

```bash
  git clone https://github.com/Ninunutsi/car-rental-backend
  cd car-rental-backend
```

#### Create and activate a virtual environment
```bash
  python3 -m venv .venv
  # Linux / macOS
  source .venv/bin/activate
  # Windows (PowerShell)
  .venv\Scripts\Activate.ps1
```

#### Install dependencies
```bash
  pip install pipenv
  pipenv install
```


#### Apply database migrations
```bash
  pipenv run python manage.py migrate
```

#### Run development server
```bash
  pipenv run python manage.py runserver
```

The API will be available at: http://127.0.0.1:8000/





### Troubleshooting

- Ensure Node.js and Git are installed

- Delete node_modules and reinstall:

```bash
 rm -rf node_modules
 npm install
```

- Check .env values

- Restart the terminal



## Technologies Used

- **Python** – main programming language
- **Django** – web framework for backend development
- **Django REST Framework (DRF)** – for building RESTful APIs
- **SQLite** – default database for development
- **Pipenv** – dependency and virtual environment management



## Project Structure

| Folder             | Description                                |
| ----------------- | ------------------------------------------ |
| /api               | Django apps for the API                     |
| /car_rental        | Project settings                            |
| /core              | Shared functionality / utilities           |
| /db.sqlite3        | SQLite database                             |
| /Pipfile           | Pipenv dependencies                         |
| /Pipfile.lock      | Locked package versions                      |
| /manage.py         | Django management script                     |



