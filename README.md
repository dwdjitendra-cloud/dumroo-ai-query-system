# Dumroo AI Query System

An AI-powered natural language query system that allows grade-level admins to query student performance data securely — powered by LangChain and Streamlit.

## Features

- Ask natural language questions about student data
- LangChain + OpenAI for query understanding
- Role-based access filtering (grade and region scoped)
- Conversational follow-ups with memory
- Modular, extensible architecture (ready for database integration)
- Real-time result display with conversation history

## Project Structure

```
dumroo-ai-assignment/
├── data/
│   └── students_data.csv          # Sample student dataset
├── src/
│   ├── __init__.py
│   ├── main.py                    # Entry point (Streamlit app)
│   ├── role_utils.py              # Role-based access filtering
│   ├── query_agent.py             # LangChain agent setup
│   ├── data_loader.py             # CSV loader
│   └── ui.py                      # Streamlit UI components
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### Prerequisites
- Python 3.9+
- OpenAI API key

### Installation

1. Clone or navigate to the project directory
```bash
cd dumroo-ai-assignment
```

2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Set up environment variables
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
OPENAI_API_KEY=your_key_here
# Optional: pick an available model or run fully offline
# OPENAI_MODEL=gpt-4o-mini
# OPENAI_OFFLINE=0    # set to 1 to force offline mode (no API calls)
```

5. Run the application
```bash
streamlit run src/main.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

### Admin Scope
Admins only see data from their assigned grade and region. By default:
- **Admin Name:** mr.jitendra
- **Grade:** 8
- **Region:** North

To change the admin scope, edit the `admin_scope` dictionary in `src/main.py`:

```python
admin_scope = {
    "name": "Your Name",
    "role": "grade_admin",
    "grade": 8,        # Change grade
    "region": "North", # Change region
}
```

### Example Queries

Try asking questions like:

- "Which students haven't submitted their homework yet?"
- "Show me quiz scores for all students"
- "Who scored highest in my region?"
- "List all upcoming quizzes scheduled for next week"
- "What is the average quiz score?"
- "How many students submitted homework?"

### Follow-up Queries

The system remembers context, so you can ask follow-up questions:

```
You: "Which students haven't submitted homework?"
AI: "Aryan Singh, Mohit Jain, Rajesh Kumar, Deepak Verma"

You: "What are their quiz scores?"
AI: "Aryan Singh - 78, Mohit Jain - 65, Rajesh Kumar - 75, Deepak Verma - 72"
```

## Features

### 1. Natural Language Querying
- Ask questions in plain English
- LangChain agent interprets and executes queries on student data

### 2. Role-Based Access Control
- Admins can only access data from their assigned grade and region
- Data filtering happens automatically before agent initialization

### 3. Conversation Memory
- The system remembers previous queries and results
- Follow-up questions understand context from earlier queries

### 4. Modular Architecture
- **data_loader.py** - Handles data loading (easily switchable to DB)
- **role_utils.py** - Manages access control logic
- **query_agent.py** - LangChain agent setup and execution
- **ui.py** - Streamlit UI components
- **main.py** - Application orchestration

## How It Works

1. **Data Loading** - Student data is loaded from CSV
2. **Role Filtering** - Data is filtered based on admin's grade and region
3. **Agent Creation** - LangChain creates a pandas agent for natural language queries
4. **Query Execution** - User's natural language question is processed by the agent
5. **Result Display** - Results are shown in the UI with conversation history

## Security

- Admins only see data within their scope (grade + region)
- API keys are stored in `.env` and never committed to version control
- Role validation prevents cross-region/grade data access

## Tech Stack

| Technology | Purpose |
|-----------|---------|
| Python | Backend language |
| Streamlit | Web UI framework |
| LangChain | Natural language agent |
| OpenAI GPT-4 Turbo | Language model |
| Pandas | Data manipulation |

## Future Enhancements

- [ ] Database integration (PostgreSQL/Supabase)
- [ ] Multi-admin role management
- [ ] Advanced filtering options
- [ ] Export query results to CSV/PDF
- [ ] Audit logging for admin queries
- [ ] Real-time data updates

## Troubleshooting

### "OPENAI_API_KEY not set"
Make sure you've created a `.env` file with your OpenAI API key:
```
OPENAI_API_KEY=sk-...
```

### "Data file not found"
Ensure `data/students_data.csv` exists in the project root.

### Agent errors
If you see model_not_found or insufficient_quota errors:
- Set `OPENAI_MODEL=gpt-4o-mini` in `.env` (or any model you have access to)
- Or set `OPENAI_OFFLINE=1` to run in offline mode using heuristic rules (no API calls)

## License

MIT License - Feel free to use and modify as needed.
