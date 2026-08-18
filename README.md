# Charity Management System (Django)

## How to Run the Project

### 1. Create and Activate Virtual Environment
```bash
# On Mac/Linux:
python3 -m venv .venv
source .venv/bin/activate

# On Windows:
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Migrations (Optional / If needed)
```bash
python manage.py migrate
```

### 4. Start the Development Server
```bash
python manage.py runserver
```

Open your browser and visit: **http://127.0.0.1:8000/**

---

## Login Credentials

### 1. Django Admin Panel (`http://127.0.0.1:8000/admin/`)
- **Username**: `admin` | **Password**: `admin`
- **Username**: `charity` | **Password**: `charity`

### 2. Website Login (`http://127.0.0.1:8000/login/`)

#### NGO Accounts (Approved):
- **Email**: `foundation@gmail.com` | **Password**: `12345` *(Helping Hands Foundation)*
- **Email**: `communities@gmail.com` | **Password**: `12345` *(Caring Communities NGO)*
- **Email**: `testngo@mail.com` | **Password**: `testngo` *(Test NGO)*

#### User / Donor Account:
- **Email**: `user@gmail.com` | **Password**: `12345`
