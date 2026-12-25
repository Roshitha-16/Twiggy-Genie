\# Twiggy Genie Architecture



\## System Architecture



```mermaid

flowchart TD

&#x20;   A\[User] --> B\[React Frontend]

&#x20;   B --> C\[FastAPI Backend]

&#x20;   C --> D\[Gemini AI Assistant]

&#x20;   D --> E\[Authenticated MCP Server]

&#x20;   E --> F\[Commerce Services]

&#x20;   F --> G\[SQLAlchemy and SQLite]

&#x20;   F --> H\[Restaurant and Dish Dataset]

&#x20;   F --> I\[Simulated Orders]

```



\## Components



\- Frontend: React and Vite

\- Backend: FastAPI and Python

\- AI model: Google Gemini

\- Authentication: JWT and bcrypt

\- Database: SQLAlchemy and SQLite

\- Hosting: Render



\## MCP Tools



1\. search\_restaurants

2\. get\_menu

3\. add\_to\_cart

4\. view\_cart

5\. preview\_order

6\. place\_order

7\. track\_order

8\. cancel\_order



\## Order Workflow



1\. User enters a natural-language request.

2\. Gemini interprets the request.

3\. MCP tools retrieve suitable food options.

4\. Selected dishes are added to the cart.

5\. The order is previewed.

6\. The user explicitly confirms.

7\. A simulated order is placed and can be tracked.



\## Security



\- JWT authentication

\- Hashed passwords

\- Server-side API keys

\- User-specific cart and order access

\- Explicit order confirmation

\- Restaurant descriptions treated as untrusted data



\## Dataset



120 restaurants, 3,000 dishes and 40 evaluation intents across six cities.



\## Limitations



Orders and payments are simulated. Free hosting may reset SQLite data.

API reliability, token-cost measurement and comprehensive constraint testing

require further improvement.



\## Live Services



Frontend: https://twiggy-genie-frontend-nlih.onrender.com



Backend: https://twiggy-genie-pqxv.onrender.com



Authenticated MCP endpoint:

https://twiggy-genie-pqxv.onrender.com/mcp

