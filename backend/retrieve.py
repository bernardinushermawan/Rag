from config import supabase, embeddings


def retrieve_documents(question, k=3):

    # Convert question into an embedding
    query_vector = embeddings.embed_query(question)

    # Perform similarity search
    response = supabase.rpc(
        "match_documents",
        {
            "query_embedding": query_vector,
            "match_count": k
        }
    ).execute()

    return response.data


# Test retrieval independently
if __name__ == "__main__":

    question = input("Enter your question: ")

    documents = retrieve_documents(question)

    for doc in documents:
        print("\nContent:", doc["content"])
        print("Metadata:", doc["metadata"])
        print("Similarity:", doc["similarity"])