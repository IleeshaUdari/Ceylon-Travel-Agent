# 🌴 Ceylon Travel Agent — AI Sri Lankan Travel Concierge & Itinerary Planner

## AI-Powered Sri Lankan Destination Discovery, Custom Itinerary & Travel Advisory System

An intelligent Sri Lankan travel planning agent built with FastAPI and Streamlit that crafts personalized multi-day itineraries, recommends cultural and coastal destinations, estimates travel logistics, and answers local tourism queries through a clean modular architecture.

The system combines:

- Modular REST API backend developed using Python and FastAPI (`main.py`, `services.py`, `models.py`)
- Intelligent travel planning & destination reasoning agent (`agent.py`, `ceylon_travel_agent.py`) backed by curated local data (`data/`)
- Interactive travel planner & itinerary studio built with Streamlit (`frontend/`, `.streamlit/`)

---

# 📌 Project Overview

Planning a trip across Sri Lanka involves balancing diverse regions, seasonal weather patterns, and travel times due to:

- Wide variety of experiences (Cultural Triangle, Hill Country, Southern Coast, Wildlife Safaris)
- Monsoon season differences between the Southwest and Northeast coasts
- Complex intercity route planning and realistic daily travel pacing
- Scattered information on local attractions, heritage sites, and cultural etiquette

This system acts as a dedicated Sri Lankan AI travel concierge that builds realistic, personalized itineraries tailored to a traveler's interests, trip duration, and budget.

The travel recommendations and itineraries are generated using:

- Domain-specific Ceylon Travel AI Agent (`ceylon_travel_agent.py` & `agent.py`)
- Curated Sri Lankan destination & route knowledge (`data/`)
- Modular FastAPI backend services & validated schemas (`main.py`, `services.py`, `models.py`)
- Automated test verification (`tests/`) and interactive Streamlit UI (`frontend/`)

---

# 🎯 Project Objectives

The objectives of this system are:

- Generate customized day-by-day Sri Lankan travel itineraries based on user preferences
- Recommend destinations across heritage, wildlife, beach, adventure, and culinary themes
- Factor in realistic travel routes, seasonal weather, and trip duration
- Provide a clean, modular FastAPI + Streamlit architecture with automated tests (`tests/`)
- Deliver an intuitive, interactive travel planning interface for tourists and explorers

---

# 🧠 AI & Backend Architecture

## Core Travel Agent & Service Engine

### FastAPI + Ceylon Travel Agent + Modular Service Layer

The system uses a structured `agent` / `services` / `models` / `data` architecture because:

- Separates HTTP API endpoints (`main.py`) from travel planning logic (`services.py`) and AI agent reasoning (`agent.py`, `ceylon_travel_agent.py`)
- Enforces strict Pydantic validation for trip requests, itineraries, and destination models (`models.py`)
- Grounds destination and route suggestions in structured Sri Lankan travel datasets (`data/`)
- Validates itinerary generation and API reliability through automated tests (`tests/`)

---

# 🔍 Travel Planning & Recommendation Pipeline

The platform processes traveler preferences across structured intelligence stages.

## Traveler Profile & Trip Input

Includes:

- Trip duration (number of days) and travel pace (Relaxed, Balanced, Fast-Paced)
- Travel interests (Culture & Heritage, Beaches, Wildlife & Nature, Tea Country, Adventure)
- Travel style & budget tier (Backpacker, Mid-Range, Luxury)
- Preferred starting point, travel month, or specific must-visit cities

---

## Day-by-Day Itinerary & Route Synthesis

Curated destination knowledge is combined with AI reasoning to produce structured travel plans:

- Logical geographic routing (e.g., Colombo $\rightarrow$ Sigiriya $\rightarrow$ Kandy $\rightarrow$ Ella $\rightarrow$ South Coast)
- Morning, afternoon, and evening activity breakdowns
- Local food, cultural tips, and seasonal travel advisories
- Estimated travel times and logistics notes between stops

---

## Data Grounding & Validation

The travel pipeline ensures practical, accurate itineraries by:

- Validating trip parameters and itinerary structures via Pydantic (`models.py`)
- Referencing curated Sri Lankan destination data (`data/`) to prevent unrealistic routes
- Verifying backend endpoints and agent logic with automated tests (`tests/`)

---

# 🏗 System Architecture

```text
Traveler User
 ↓
Streamlit Travel Planner Studio (frontend/)
 ↓
FastAPI Backend Service (main.py)
 ↓
Pydantic Request & Itinerary Models (models.py)
 ↓
Travel Service & Ceylon AI Agent (services.py → agent.py / ceylon_travel_agent.py)
 ↓
Curated Sri Lankan Destination Knowledge (data/)
 ↓
Personalized Day-by-Day Ceylon Itinerary & Travel Advice
```

---

# 🖥 User Interface (Streamlit)

The frontend studio was developed using:

## Streamlit

The UI allows travelers to design custom Sri Lankan trips and ask destination questions effortlessly without touching backend code.

Users can:

- Configure trip duration, travel month, budget, and preferred themes
- Generate structured day-by-day Sri Lankan travel itineraries
- Ask follow-up questions about specific cities, trains, wildlife parks, or beaches
- Review and export their customized travel plan in a clean interface

---

# ✨ UI Features

## Trip Customization Panel

The user can specify:

- Number of days & travel season
- Interest tags (Heritage, Wildlife, Beaches, Hill Country, Food)
- Budget level & travel group type (Solo, Couple, Family)
- Custom travel concierge questions

---

## Itinerary Generation Process

The application:

1. Receives trip preferences or travel questions in Streamlit (`frontend/`)
2. Sends structured request to the FastAPI backend (`main.py`)
3. Validates input fields via `models.py`
4. Orchestrates destination selection and itinerary building via `services.py` and `ceylon_travel_agent.py`
5. Renders a structured day-by-day travel plan in the UI

---

## Output

The application displays:

- Complete day-by-day Sri Lankan itinerary
- Recommended sights, cultural highlights, and local experiences
- Route flow & seasonal travel tips
- Interactive Q&A responses from the Ceylon Travel Agent

---

# 🛠 Technology Stack

## Programming

- Python

## Backend & API

- FastAPI (`main.py`)
- Uvicorn
- Pydantic (`models.py`)

## AI Agent & Domain Logic

- Ceylon Travel AI Agent (`agent.py`, `ceylon_travel_agent.py`)
- Travel Planning Service Layer (`services.py`)
- Curated Destination Datasets (`data/`)

## Frontend & Testing

- Streamlit (`frontend/`, `.streamlit/`)
- Automated Test Suite (`tests/`)

## Development Tools

- Visual Studio Code
- Git

---

# 📂 Project Structure

```text
Ceylon-Travel-Agent/
│
├── .streamlit/
│     Streamlit configuration & theme settings
│
├── data/
│     Curated Sri Lankan destinations, routes & tourism knowledge
│
├── frontend/
│     Streamlit interactive travel planner & concierge UI
│
├── tests/
│     Automated unit & endpoint test suite
│
├── agent.py
│     Core AI agent orchestration & reasoning interface
│
├── ceylon_travel_agent.py
│     Sri Lankan domain-specific travel planner & itinerary logic
│
├── main.py
│     FastAPI application entry point & REST endpoints
│
├── models.py
│     Pydantic schemas for trip requests, itineraries & responses
│
├── services.py
│     Business logic layer connecting API routes, data & AI agent
│
├── requirements.txt
│     Project dependencies
│
└── README.md
```

---

# ⚙ Installation

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

## 2. Configure environment variables

Set your LLM API key in a `.env` file or system environment:

```env
OPENAI_API_KEY=your_api_key_here
```

---

# ▶ Run Application

## Step 1: Start the FastAPI backend

```bash
uvicorn main:app --reload
```

## Step 2: Start the Streamlit frontend

```bash
streamlit run frontend/app.py
```

The application will open in your browser.

---

# 🧪 Run Tests

Execute the automated test suite:

```bash
pytest tests/
```

---

# 🔄 System Workflow

```text
Traveler Preferences & Query
        ↓
Streamlit Travel Planner (frontend/)
        ↓
FastAPI Validation (main.py & models.py)
        ↓
Travel Service & Ceylon AI Agent
        ↓
Sri Lankan Destination Data Grounding
        ↓
Day-by-Day Itinerary Synthesis
        ↓
Interactive Travel Plan Display
```

---

# 📊 System Evaluation

The travel agent is evaluated using:

## Route & Seasonal Accuracy

Verifies that suggested itineraries follow practical Sri Lankan geography and monsoon patterns.

---

## API & Schema Reliability

Ensures 100% structured Pydantic validation and passing `pytest` checks across endpoints.

---

## Response Latency

Measures FastAPI + AI agent turnaround time for multi-day itinerary generation.

---

# 🌐 Repository Visibility

This is a **Public Repository**.

The source code, FastAPI backend, Ceylon travel agent, test suite, and Streamlit frontend are open for portfolio review and demonstration.

---

# 🚀 Future Improvements

Future upgrades:

- Interactive map route visualization across Sri Lankan destinations
- Live weather forecast integration for each stop on the itinerary
- Estimated accommodation, transport, and attraction ticket budget calculator
- Exportable PDF / printable travel itinerary brochure
- Cloud deployment with Docker
- Multi-language support for international travelers

---

# 👨‍💻 Developed By
 FastAPI + Ceylon Travel AI Agent + Streamlit Application Built ❤️ by <a href="https://github.com/IleeshaUdari"><strong>M.G.Ileesha Udari Sasmitha</strong></a>
````[cite: 12]
