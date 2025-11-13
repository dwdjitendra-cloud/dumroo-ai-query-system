# Dumroo AI Query System - Setup Instructions

## Project Location
The Streamlit application has been created in this project directory at:
```
/tmp/cc-agent/60049087/project/
```

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables
```bash
cp .env.example .env
```

Then edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-key-here
```

### 3. Run the Application
```bash
streamlit run src/main.py
```

The app will open at `http://localhost:8501`

## Project Structure
```
project/
├── data/
│   └── students_data.csv          # Sample dataset with 10 students
├── src/
│   ├── __init__.py
│   ├── main.py                    # Streamlit entry point
│   ├── data_loader.py             # CSV data loading
│   ├── role_utils.py              # Role-based access control
│   ├── query_agent.py             # LangChain agent setup
│   └── ui.py                      # Streamlit UI components
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
└── README.md                      # Full documentation
```

## Features Implemented

- LangChain-powered natural language querying
- OpenAI model support for query understanding (configurable)
- Role-based access filtering (grade + region scoping)
- Streamlit interactive UI
- Conversation memory for follow-up queries
- Modular, extensible architecture
- Sample dataset with 10 students

## Default Admin Scope
```
Name: mr.jitendra
Grade: 8
Region: North
```

To change, edit `src/main.py` and modify the `admin_scope` dictionary.

## Example Queries to Try
- "Which students haven't submitted their homework?"
- "Show me quiz scores for all students"
- "Who scored highest?"
- "List all upcoming quizzes"
- "What is the average quiz score?"

## Key Components

### 1. role_utils.py (Role-Based Access)
Filters dataframe based on admin's grade and region scope.

### 2. query_agent.py (LangChain Agent)
Creates a pandas agent powered by GPT-4 Turbo for natural language queries.

### 3. data_loader.py (Data Loading)
Loads student CSV data - easily switchable to database in the future.

### 4. ui.py (Streamlit Components)
Modular UI components for sidebar, main interface, and results display.

### 5. main.py (Application Orchestration)
Orchestrates all components and manages session state for conversation history.

## Database Ready
The code is structured to easily integrate with Supabase or any database.
Just replace the `data_loader.py` function with database queries.

## Requirements
- Python 3.9+
- OpenAI API key with GPT-4 Turbo access
- Internet connection

## Troubleshooting
- Missing OPENAI_API_KEY? Check your `.env` file
- Data not loading? Verify `data/students_data.csv` exists
- Agent errors? Ensure OpenAI account has sufficient credits
