"""
ai.py - Week 12: ask an AI model questions about your own data.

Groq (free tier) and OpenAI both use the `openai` library, so the code is the same.
Only the settings below change.
"""


from openai import OpenAI, OpenAIError
import pandas as pd

# ---- Settings ------------------------------------------------------------------
AI_PROVIDER = "groq"            
AI_SETTINGS = {
    "groq":   {"base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-120b"},
    "openai": {"base_url": None,                              "model": "gpt-4o-mini"},
}
# Model names change over time. If you get a "model not found" error, look at the
# provider's current model list and paste a current name into "model" above.

# system prompt: the AI is told to answer only from the summary of the dataset, not from its own knowledge.
SYSTEM_PROMPT = (
    "You are a careful data assistant inside a small app. You are given a summary "
    "of the app's dataset. Answer using only that summary. If the summary does not "
    "contain the answer, say so instead of guessing. Keep answers short."
)

def build_data_summary(df, sample_rows=5, question=""):
    """Turn a DataFrame into a short piece of text the AI can read.

    We send a SUMMARY, not the whole table: it is cheaper and faster,
    and it keeps the rest of your data private.
    """
    # Build a summary of the dataset.
    lines = [f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}."]
    # Show a summary of the numeric columns.
    numbers = df.select_dtypes("number").drop(columns=["row_id"], errors="ignore")
    # If there are numeric columns, add their count, mean, min, and max to the summary.
    if not numbers.empty:
        lines.append("Numeric columns (count, mean, min, max):")
        lines.append(numbers.describe().loc[["count", "mean", "min", "max"]].round(2).to_string())

    # Show a summary of the categorical columns.
    for column in df.select_dtypes(exclude="number").columns:
        # If the column has a short list of categories, show the counts of each category.
        if 1 < df[column].nunique() <= 20:                       
            counts = df[column].value_counts().head(10)
            lines.append(f"Rows per {column}: " + ", ".join(f"{k}: {v}" for k, v in counts.items()))

    # Show the first few rows of the dataset.
    lines.append(f"First {sample_rows} rows:")
    lines.append(df.head(sample_rows).to_string(index=False))

    # If the user asked a question, find any rows that mention values from the question.
    if question:
        question_lower = question.casefold()
        matching_rows = []
        # Check each non-numeric column for values that are mentioned in the question.
        for column in df.select_dtypes(exclude="number").columns:
            values = df[column].dropna().astype(str)
            mentioned = values[
                values.map(lambda value: value.casefold() in question_lower)
            ].unique()
            # If any values from this column are mentioned in the question, add the matching rows to the list.
            if len(mentioned):
                matching_rows.append(df[df[column].astype(str).isin(mentioned)])
        # If any matching rows were found, add them to the summary.
        if matching_rows:
            relevant = pd.concat(matching_rows).drop_duplicates()
            lines.append("Relevant dataset rows:")
            lines.append(relevant.to_string(index=False))
    return "\n".join(lines)

def make_client(api_key):
    """Create the AI client for the provider chosen above."""
    # Create the AI client with the provided API key and base URL.
    settings = AI_SETTINGS[AI_PROVIDER]
    # If the base URL is None, the OpenAI library will use its default URL.
    return OpenAI(api_key=api_key, base_url=settings["base_url"])


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Ask one question about the data. Returns the answer as text.

    history: the earlier chat, a list of {"role": ..., "content": ...} dictionaries.
    client:  can be passed in for testing, so no real network call is made.
    """
    # If no client is passed in, create one using the provided API key.
    if client is None:
        # If no API key is provided, return an error message.
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    # Set the initial messages for the chat.
    messages = [ 
        {"role": "system", "content": build_data_summary(df, question=question)},
    ]  # Set the system message to the data summary.
    # Add any previous messages from the chat history, if provided.
    messages += history or []
    # Add the user's question as the last message.
    messages.append({"role": "user", "content": question})

    # Send the messages to the AI model and get the response.
    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        )
    # If the AI service returns an error, return a message with the error details.
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    return response.choices[0].message.content
