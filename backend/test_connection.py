from config import supabase, embeddings

response = supabase.table("documents") \
    .select("id") \
    .limit(1) \
    .execute()

print("Supabase connected successfully!")
print(response.data)

vector = embeddings.embed_query("Hello world")

print("Embedding dimensions:", len(vector))
print("First 5 values:", vector[:5])