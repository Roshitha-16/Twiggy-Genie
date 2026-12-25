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



\## Evaluation Results - 25 December 2026



| Metric | Baseline | Cloud Follow-up |

|---|---:|---:|

| Cases evaluated | 25 | 25 |

| Successful cases | 11 | 18 |

| Task success rate | 44% | 72% |

| Constraint violations observed | 0 | 0 |

| API error cases | 10 | 1 |

| Average latency (seconds) | 6.779 | 22.045 |

| Token usage coverage | 0/25 | 24/25 |



After further improvements, targeted local regression tests

for intents 22 and 23 both passed without observed violations.



The full 25-case follow-up score remains 72%.

Some unsuccessful intents involve unavailable dataset entries.

Complete cost estimation remains unavailable because one case

lacked usage data.



Evaluation evidence:

\- \[Baseline report](evals/evaluation\_summary.json)

\- \[Cloud follow-up report](evals/followup\_summary.json)



## Evaluator Access and AI Usage

Demo access: click Try Demo. See .env.example for configuration.

POST https://twiggy-genie-pqxv.onrender.com/api/eval/token

Example profile: {"diet": "veg", "allergens": [], "city": "Bengaluru", "budget": 500}

Use the returned token as the Bearer token at https://twiggy-genie-pqxv.onrender.com/mcp.

AI usage: ChatGPT assisted with code generation, debugging, testing and documentation. I configured, deployed and tested the application.

Limitations: 72% full cloud evaluation success; complete cost unavailable; free-tier cold starts; temporary SQLite storage; true streaming and persistent preference memory not implemented.
