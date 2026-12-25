\# Twiggy Genie



An AI-powered food ordering assistant built for India AI Open Round 2.



\## Live Demo

https://twiggy-genie-frontend-nlih.onrender.com



\## API Documentation

https://twiggy-genie-pqxv.onrender.com/docs



\## Features

\- Gemini AI assistant

\- Authenticated MCP integration

\- Restaurant and menu search

\- Dietary, allergy and budget filtering

\- Shopping cart and order preview

\- Explicit confirmation before simulated ordering

\- Order tracking and cancellation



\## Technology Stack

React, Vite, FastAPI, Python, SQLAlchemy, SQLite, JWT, Gemini and MCP.



\## Run Locally

Install backend dependencies:

pip install -r requirements.txt



Start backend:

python -m uvicorn backend.main:app --reload



Start frontend in another terminal:

cd frontend

npm install

npm run dev



Configure JWT and Gemini secrets in a private .env file.



\## Evaluation Results

\- Recorded cases: 25

\- Successful cases: 11

\- Success rate: 44%

\- Recorded constraint violations: 0

\- Average tool calls: 4

\- Average active latency: 6.779 seconds

\- API or connection errors: 10

\- Token cost: Not measured



Some cases failed because the local backend was unavailable. Further reliability testing is required.



\## Deployment

Hosted on Render. Orders are simulated.

The free backend may sleep and lose local database state.



\## Author

Vappangi Roshitha

