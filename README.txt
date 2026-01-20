FLIGHT OPTIMIZER - SETUP AND RUN INSTRUCTIONS
==============================================

This project consists of two parts:
1. A Python CLI script for finding the cheapest flight per kilometer
2. A web application with React frontend and Django backend

PREREQUISITES
-------------
- Python 3.8 or higher
- Node.js 16 or higher and npm
- pip (Python package manager)

INSTALLATION
------------

1. Install Python dependencies:
   cd /Users/apple/Documents/projects/Assesment
   pip install -r requirements.txt

2. Make the Python script executable:
   chmod +x flight_optimizer.py

3. Install Node.js dependencies for the frontend:
   npm install

RUNNING THE APPLICATION
----------------------

Part 1: Command Line Script
----------------------------
You can run the Python script directly from the command line:

./flight_optimizer.py --from "London" --to "Paris" "Berlin" "Rome"

Or using Python:
python flight_optimizer.py --from "London" --to "Paris" "Berlin" "Rome"

The script will output:
- The destination with the best flight (lowest price per kilometer)
- The price in dollars per kilometer

Example output:
Paris
$0.25/km

Part 2: Web Application
-----------------------
The web application requires both backend and frontend to be running.

Step 1: Start the Django backend server
---------------------------------------
Open a terminal and run:
cd /Users/apple/Documents/projects/Assesment/backend
python manage.py runserver

The backend will start on http://localhost:8000

Step 2: Start the React frontend
--------------------------------
Open a new terminal and run:
cd /Users/apple/Documents/projects/Assesment
npm run dev

The frontend will start on http://localhost:3000

Step 3: Access the application
------------------------------
Open your web browser and navigate to:
http://localhost:3000

You should see the Flight Optimizer interface where you can:
- Enter a departure city
- Enter one or more destination cities (comma or newline separated)
- Click "Find Best Flight" to see the result

TESTING
-------

To test the CLI script:
./flight_optimizer.py --from "New York" --to "Los Angeles" "Chicago" "Miami"

To test the web application:
1. Make sure both servers are running (backend on port 8000, frontend on port 3000)
2. Open http://localhost:3000 in your browser
3. Enter "London" as departure city
4. Enter "Paris, Berlin, Rome" as destination cities
5. Click "Find Best Flight"
6. You should see the best destination and price per kilometer

NOTES
-----
- The application uses the Kiwi.com Tequila API to search for flights
- Flight searches are limited to the next 24 hours
- The script calculates distance using the Haversine formula
- If no flights are found for a destination, it will be skipped
- The API key is included in the code (as provided in the assignment)

TROUBLESHOOTING
---------------
- If you get "Module not found" errors, make sure all Python dependencies are installed
- If the frontend can't connect to the backend, ensure the backend is running on port 8000
- If you get CORS errors, check that django-cors-headers is installed and configured
- Make sure both servers are running before testing the web application
