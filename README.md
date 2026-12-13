# VELORA — E-Commerce Shopping Website

A web-based e-commerce shopping platform developed using Python and Django. VELORA provides customers with an interactive shopping experience, including product browsing, user accounts, wishlist management, shopping cart, checkout, and order management.

## Project Overview

VELORA is a team-based Software Development project designed to demonstrate the development and integration of a complete e-commerce website using Django.

The system allows users to explore products, manage their accounts, add products to their wishlist and cart, and place orders through a structured checkout process.

## Key Features

### 1. Home & Product Browsing
- Interactive homepage.
- Product listing and product details.
- Product categories.
- Product search functionality.
- Featured products.

### 2. User Account Management
- User registration and login.
- User logout.
- Profile management.
- Update profile information.
- Wishlist management.

### 3. Shopping Cart & Checkout
- Add products to the shopping cart.
- Update cart quantities.
- Remove products from the cart.
- Checkout functionality.

### 4. Order Management
- Order placement and confirmation.
- Order number generation.
- Order details.
- Order history and status management.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.13 | Backend programming |
| Django 6.1.3 | Web application framework |
| SQLite | Database |
| HTML5 | Website structure |
| CSS3 | Styling |
| Bootstrap 5.3.3 | Responsive user interface |
| Bootstrap Icons | Interface icons |
| Git & GitHub | Version control and collaboration |
| GitHub Actions | CI/CD workflows |
| PythonAnywhere | Website hosting |

## Project Structure

```text
E-COMMERCE-WEBSITE-PYTHON-PROJECT/
│
├── accounts/
│   ├── migrations/
│   ├── templates/
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── cart/
│
├── orders/
│   ├── templates/
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── store/
│   ├── migrations/
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── ecommerce/
│   ├── settings.py
│   └── urls.py
│
├── static/
├── templates/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       ├── staging.yml
│       └── production.yml
│
├── manage.py
├── requirements.txt
└── README.md
```

## Installation and Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/hajrahsaqib9-HS/E-COMMERCE-WEBSITE-PYTHON-PROJECT.git
```

### 2. Navigate to the Project Folder

```bash
cd E-COMMERCE-WEBSITE-PYTHON-PROJECT
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows:

```powershell
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Run the Development Server

```bash
python manage.py runserver
```

Open the following address in your browser:

`http://127.0.0.1:8000/`

## Testing

The project includes Django automated tests for its main application modules.

Run all tests:

```bash
python manage.py test
```

Run individual application tests:

```bash
python manage.py test store
python manage.py test accounts
python manage.py test cart
python manage.py test orders
```

Check the Django project configuration:

```bash
python manage.py check
```

## CI/CD Workflows

VELORA uses GitHub Actions to automate code validation and support production deployment.

### 1. Team CI Pipeline
- Runs on pushes to team development branches.
- Runs when pull requests target the main branch.
- Installs project dependencies.
- Executes Django system checks and application tests.

### 2. Staging CI Pipeline
- Triggered by pushes and pull requests targeting the `developer` branch.
- Installs dependencies.
- Runs Django system checks.
- Executes application test suites.
- Validates changes before production integration.

**Note:** Staging is currently an automated validation workflow, not a separately hosted staging website.

### 3. Production CD Pipeline
- Runs production checks when changes are pushed to `main`.
- Supports manual workflow execution.
- Reloads the PythonAnywhere website through its API when manually triggered.

**Deployment Note:** The PythonAnywhere Free account requires the production code to be updated manually through its Bash console using Git. The production reload workflow is triggered after the code update.

## Deployment

VELORA is hosted on PythonAnywhere.

**Live Website:** https://bintesaqib.pythonanywhere.com/

The production website uses PythonAnywhere hosting with SQLite as its database.

## Team Contributions

| Team Member | Responsibilities |
|---|---|
| Hajrah Saqib (Developer) | Home page and product browsing |
| Hareem  | User accounts and authentication |
| Rida | Shopping cart and checkout |
| Emaan | Order management |

All team members contributed to integration, testing, and project development.

## Project Scope and Limitations

- Payment method selection is recorded; online payment processing is not implemented.
- The project does not include email notifications.
- No separate mobile application is included.
- Staging validation is performed through GitHub Actions rather than a separate staging website.

## Project Status

VELORA is a developed and deployed academic e-commerce project. Its application modules, automated tests, GitHub Actions workflows, and PythonAnywhere hosting form part of the project deliverables.

## License

This project was developed for academic and educational purposes.
