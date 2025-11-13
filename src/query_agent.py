import os
import pandas as pd
from langchain_openai import ChatOpenAI
# ConversationBufferMemory moved between versions; support both import paths
_HAS_MEMORY = True
try:
    from langchain.memory import ConversationBufferMemory  # type: ignore
except Exception:  # pragma: no cover
    try:
        from langchain_community.memory import ConversationBufferMemory  # type: ignore
    except Exception:
        _HAS_MEMORY = False
        class ConversationBufferMemory:  # type: ignore
            """Minimal fallback memory that safely no-ops if LangChain memory is unavailable."""
            def __init__(self, memory_key: str = "chat_history", return_messages: bool = True):
                self.memory_key = memory_key
                self.return_messages = return_messages
                self._history = []

            def load_memory_variables(self, inputs=None):
                return {self.memory_key: list(self._history)}

            def save_context(self, inputs, outputs):
                self._history.append({"inputs": inputs, "outputs": outputs})

try:
    
    from langchain.agents import create_pandas_dataframe_agent  # type: ignore
    _HAS_LANGCHAIN_PANDAS_AGENT = True
except Exception:
    # Function not available in this LangChain build
    _HAS_LANGCHAIN_PANDAS_AGENT = False


class PandasQueryAgent:
    """Lightweight fallback agent that asks the LLM to generate pandas code.

    It prompts the model to produce a single Python code block operating on a
    dataframe named `df` and assigning the final human-readable answer to a
    variable `answer`. The code is executed in a restricted sandbox.
    """

    def __init__(self, llm, df: pd.DataFrame):
        self.llm = llm
        self.df = df

    def _build_prompt(self, question: str) -> str:
        return (
            "You are a Python/pandas expert. Given a pandas DataFrame named df with columns: "
            f"{list(self.df.columns)}.\n"
            "Write Python code (only the code, no explanations) that computes the answer to: \n"
            f"'{question}'.\n"
            "Rules:\n"
            "1. Do not import anything. Assume pandas is already available as `pd`.\n"
            "2. Use only safe pandas operations (filtering, selecting, grouping, aggregation).\n"
            "3. Assign the final human readable result (string, number, dataframe head, list) to a variable named answer.\n"
            "4. At the end, include a single line: print(answer).\n"
            "5. Keep code short.\n"
        )

    def invoke(self, inputs):
        question = inputs.get("input", "")
        prompt = self._build_prompt(question)
        llm_response = self.llm.invoke(prompt)
        code = getattr(llm_response, "content", str(llm_response))

        # Extract code (if model wraps in markdown fences)
        if "```" in code:
            parts = code.split("```")
            # pick the first fenced code segment if present
            for segment in parts:
                if segment.strip().startswith("python"):
                    code = "\n".join(segment.splitlines()[1:])
                    break
                elif not segment.strip().startswith("python") and ("\n" in segment or "print(" in segment):
                    code = segment
                    break

        local_vars = {"df": self.df, "pd": pd}
        safe_globals = {"__builtins__": {"len": len, "min": min, "max": max, "sum": sum, "sorted": sorted, "range": range}}
        try:
            exec(code, safe_globals, local_vars)  # noqa: S102 (intentional sandboxed exec)
            answer = local_vars.get("answer")
            if answer is None:
                # Try to capture last printed value if answer not set
                answer = "No 'answer' variable was produced."
            return {"output": str(answer)}
        except Exception as e:
            return {"output": f"Error executing generated code: {e}"}


class SimpleRuleAgent:
    """Heuristic, no-LLM fallback that answers a few common queries over df."""

    def __init__(self, df: pd.DataFrame):
        self.df = df

    def invoke(self, inputs):
        q = (inputs.get("input", "") or "").strip()
        if not q:
            return {"output": "Please provide a question."}
        text = q.lower()
        df = self.df.copy()

        # Normalize date columns if present
        for col in ["quiz_date", "upcoming_quiz_date"]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")

        try:
            # 1) Who hasn't submitted homework
            if ("haven't" in text or "havent" in text or "not submitted" in text) and "homework" in text:
                if "homework_submitted" in df.columns and "student_name" in df.columns:
                    pending = df[df["homework_submitted"].astype(str).str.lower().isin(["no", "false", "0"])]
                    if pending.empty:
                        return {"output": "Everyone has submitted homework."}
                    names = ", ".join(pending["student_name"].astype(str).tolist())
                    return {"output": f"Students who haven't submitted homework: {names}"}

            # 2) Quiz scores list
            if ("quiz score" in text or "scores" in text) and "highest" not in text and "average" not in text:
                if {"student_name", "quiz_score"}.issubset(df.columns):
                    rows = [f"{r.student_name} - {r.quiz_score}" for r in df[["student_name", "quiz_score"]].itertuples(index=False)]
                    if not rows:
                        return {"output": "No quiz scores available."}
                    return {"output": "Quiz scores:\n" + "\n".join(rows)}

            # 3) Highest score
            if "highest" in text or "top" in text:
                if {"student_name", "quiz_score"}.issubset(df.columns) and not df.empty:
                    idx = df["quiz_score"].astype(float).idxmax()
                    row = df.loc[idx]
                    return {"output": f"Highest score: {row['student_name']} - {row['quiz_score']}"}

            # 4) Upcoming quizzes (generic or next week)
            if "upcoming" in text and "quiz" in text:
                if {"student_name", "upcoming_quiz_date"}.issubset(df.columns):
                    now = pd.Timestamp.now(tz=None).normalize()
                    upcoming = df.dropna(subset=["upcoming_quiz_date"]).copy()
                    if "next week" in text:
                        in_7 = now + pd.Timedelta(days=7)
                        upcoming = upcoming[(upcoming["upcoming_quiz_date"] >= now) & (upcoming["upcoming_quiz_date"] <= in_7)]
                    upcoming = upcoming.sort_values("upcoming_quiz_date").head(10)
                    if upcoming.empty:
                        return {"output": "No upcoming quizzes found."}
                    lines = [f"{r.student_name}: {r.upcoming_quiz_date.date()}" for r in upcoming.itertuples(index=False)]
                    return {"output": "Upcoming quizzes:\n" + "\n".join(lines)}

            # 5) Average quiz score
            if "average" in text and "quiz" in text:
                if "quiz_score" in df.columns and not df.empty:
                    avg = float(pd.to_numeric(df["quiz_score"], errors="coerce").dropna().mean())
                    return {"output": f"Average quiz score: {avg:.2f}"}

            # 6) List students
            if ("list" in text or "show" in text) and "student" in text:
                if "student_name" in df.columns:
                    names = ", ".join(df["student_name"].astype(str).tolist())
                    return {"output": f"Students: {names}"}

            # 7) Performance data "last week"
            if ("performance" in text or "scores" in text or "quiz" in text) and "last week" in text:
                if "quiz_date" in df.columns:
                    now = pd.Timestamp.now(tz=None).normalize()
                    one_week_ago = now - pd.Timedelta(days=7)
                    recent = df[df["quiz_date"].between(one_week_ago, now, inclusive="both")]
                    if recent.empty:
                        return {"output": "No performance data from last week in your scope."}
                    # Provide summary stats
                    msg_lines = ["Performance last 7 days:"]
                    if "quiz_score" in recent.columns:
                        s = pd.to_numeric(recent["quiz_score"], errors="coerce").dropna()
                        if not s.empty:
                            msg_lines.append(f"- Count: {len(s)}")
                            msg_lines.append(f"- Average score: {s.mean():.2f}")
                            msg_lines.append(f"- Max score: {s.max():.2f}")
                            msg_lines.append(f"- Min score: {s.min():.2f}")
                    # Show a few rows
                    cols = [c for c in ["student_name", "class", "quiz_score", "quiz_date"] if c in recent.columns]
                    preview = recent[cols].head(10)
                    msg_lines.append("\nTop rows:\n" + preview.to_string(index=False))
                    return {"output": "\n".join(msg_lines)}

            return {"output": "Offline mode: I couldn't interpret that query. Try: 'Which students haven't submitted homework?', 'Show quiz scores', 'Who scored highest?', 'List upcoming quizzes', or 'Average quiz score'."}
        except Exception as e:
            return {"output": f"Offline mode error: {e}"}


def create_agent(df: pd.DataFrame):
    """Create an agent + memory for querying a DataFrame.

    Tries to use LangChain's built-in pandas agent if available; otherwise falls
    back to a lightweight custom `PandasQueryAgent` implementation.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set in environment variables. Please add it in your .env file.")

    # Pick model (allow override via env var to avoid model-not-found errors)
    model_id = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # Initialize OpenAI LLM with broad compatibility across versions
    try:
        llm = ChatOpenAI(model=model_id, temperature=0, api_key=api_key)
    except TypeError:
        # Older versions may expect openai_api_key or rely on env var
        os.environ["OPENAI_API_KEY"] = api_key
        try:
            llm = ChatOpenAI(model_name=model_id, temperature=0, openai_api_key=api_key)  # type: ignore[arg-type]
        except Exception:
            llm = ChatOpenAI(temperature=0)  # rely on env var

    # Create memory to store previous conversations
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

    offline_flag = os.getenv("OPENAI_OFFLINE", "0").lower() in {"1", "true", "yes"}

    if offline_flag:
        agent = SimpleRuleAgent(df)
        # lightweight memory even in offline
        memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
        return agent, memory

    if _HAS_LANGCHAIN_PANDAS_AGENT:
        # Create the agent to handle natural language queries over the DataFrame
        agent = create_pandas_dataframe_agent(
            llm,
            df,
            verbose=False,
            allow_dangerous_code=True,
        )
    else:
        agent = PandasQueryAgent(llm, df)

    # Keep a reference to df for offline fallback
    try:
        setattr(agent, "_df", df)
    except Exception:
        pass

    return agent, memory


def run_query(agent, query: str, memory):
    """
    Execute a query using the AI agent and retain context in memory.
    """
    try:
        result = agent.invoke({"input": query})
        if isinstance(result, dict):
            output = result.get("output", str(result))
        else:
            output = str(result)

        # Detect LLM/model errors inside string and fallback
        error_markers = ["model_not_found", "insufficient_quota", "rate_limit", "Error executing generated code"]
        if any(m in output for m in error_markers):
            raise RuntimeError(output)
        return output
    except Exception as e:
        msg = str(e)
        # Try offline heuristic fallback if df is available
        df = getattr(agent, "_df", None)
        if df is not None:
            offline = SimpleRuleAgent(df)
            offline_result = offline.invoke({"input": query})
            if isinstance(offline_result, dict):
                return offline_result.get("output", str(offline_result))
            return str(offline_result)
        return f"Error processing query: {msg}"
