
from langchain_ollama import ChatOllama

# Initialize the local Gemma model
llm = ChatOllama(
    model="gemma3:1b",
    temperature=0
)

# Function to communicate with the LLM
def ask_llm(question):

    response = llm.invoke(question)

    return response.content


# Test the model connection
if __name__ == "__main__":

    question = """
    I am looking for Data Science and GenAI jobs
    in Hyderabad and Bangalore.

    Identify the job roles and locations
    from my request.
    """

    answer = ask_llm(question)

    print("Gemma Response:")
    print(answer)
