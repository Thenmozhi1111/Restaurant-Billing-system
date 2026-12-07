# Restaurant Billing System

A Flask restaurant ordering and billing website backed by MySQL. Customers can browse the restaurant pages, enter customer and table details, select menu items with quantities, and submit an order to generate a bill.

## Features

- Responsive home, about, menu, order, and contact pages
- Mobile navigation menu
- Food selection with displayed prices and quantities
- Order and customer records stored in MySQL
- Bill page showing the order total

## Requirements

- Python 3
- MySQL Server
- pip

## Database Setup

1. Open `Restaurant building system.sql` in MySQL Workbench.
2. Connect to your MySQL server and run the script once on a fresh database. It creates the `RestaurantDB` database, tables, restaurant tables, and sample menu items.
3. Configure the database environment variables listed below. Do not commit database credentials to GitHub.

## Install and Run

From the project directory, create and activate a virtual environment, then install the dependencies:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3306"
$env:DB_USER = "your_mysql_user"
$env:DB_PASSWORD = "your_mysql_password"
$env:DB_NAME = "RestaurantDB"
```

Alternatively, copy `.env.example` to `.env` and fill in your local database credentials. The `.env` file is ignored by Git.

Start the application from the project directory:

```powershell
python app.py
```

Open <http://127.0.0.1:5000> in your browser. Use the root `app.py` as the application entry point.

## Deploy to Vercel

The repository includes `vercel.json` to route website requests to the Flask app and `requirements.txt` for Python dependencies. Import the repository into Vercel with the project root (the folder containing `app.py` and `vercel.json`) as the Root Directory.

For menu and order pages to work, use a hosted MySQL database that is reachable from Vercel. In the Vercel project's **Settings > Environment Variables**, set:

- `DB_HOST` - hosted MySQL server hostname (not `localhost`)
- `DB_PORT` - MySQL port, usually `3306`
- `DB_USER` - database username
- `DB_PASSWORD` - database password
- `DB_NAME` - database name, usually `RestaurantDB`

Run the SQL setup script against that hosted database, then redeploy after adding or changing environment variables. Vercel environment variables are configured in the project dashboard; do not upload `.env` to GitHub. The home, about, menu overview, and contact pages do not require a database connection. Database-backed pages return HTTP 503 with a configuration message until the database is reachable.

## Pages

| URL | Page |
| --- | --- |
| `/` | Home |
| `/about` | About |
| `/menus` | Restaurant menu |
| `/menu` | Place an order |
| `/contact` | Contact |

After a valid order is submitted, the application displays the bill. The bill's **Proceed to Payment** button currently points to `/payment`, but a payment route or payment provider has not been implemented yet.

## Project Structure

```text
app.py                          Flask application entry point
.env.example                    Local database environment template
.gitignore                      Excludes local secrets and Python files
requirements.txt                Python package dependencies
vercel.json                     Vercel routing configuration
Restaurant building system.sql Database schema and sample data
Templates/                      Jinja HTML templates
static/                         Images and shared static assets
```
