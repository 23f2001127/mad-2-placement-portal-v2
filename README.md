# Fischel - Placement Portal Application

Fischel is a placement portal web-application created to simplify company registrations, student registrations, arranging placement drives and applying for placements and managing placement and application data.

- Milestone 0 ---> Status: Complete ---> Progress: 5%
- Milestone 1 ---> Status: Complete ---> Progress: 20%
- Milestone 2 ---> Status: Complete ---> Progress: 30%
- Milestone 3 ---> Status: Complete ---> Progress: 45%
- Milestone 4 ---> Status: Complete ---> Progress: 60%
- Milestone 5 ---> Status: Complete ---> Progress: 73%
- Milestone 6 ---> Status: Complete ---> Progress: 85%
- Milestone 7 ---> Status: Complete ---> Progress: 95%
- Milestone 8 ---> Status: Complete ---> Progress: 100%

To run the app, follow these steps:
- In a terminal run: `python3 -m venv venv`
- Then open 3 more terminals
- In all 4 terminals run: `source venv/bin/activate` 
- In any one of the terminals run: `pip install -r requirements.txt`
- In 1st terminal run: `sudo service redis-server start` and `redis-cli ping` 
- In 2nd terminal run: `python app.py`
- In 3rd terminal run: `celery -A app.celery worker --loglevel=info`
- In 4th terminal run: `celery -A app.celery beat --loglevel=info`
- To use the web app visit run: http://127.0.0.1:5000
- To test automated emails visit run: http://localhost:5000/test-scheduled-jobs

Developed By:
Antareep Ghosh
IITM BS in Data Science
23F2001127

