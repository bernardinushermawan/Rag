from retrieve import retrieve_documents
from generate import generate_answer


def rag(question):

    # 1. Retrieve relevant documents
    documents = retrieve_documents(question, k=3)

    # 2. Generate answer
    answer = generate_answer(question, documents)

    return answer


if __name__ == "__main__":

    print("RAG Document Assistant")
    print("Type 'exit' to quit.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        answer = rag(question)

        print("\nAI:", answer)