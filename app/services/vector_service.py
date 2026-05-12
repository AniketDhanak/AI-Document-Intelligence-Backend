import chromadb

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="invoice_documents"
)

def store_chunks(chunks, embeddings, metadata):

    ids = [f"{metadata['invoice_id']}_{i}" for i in range(len(chunks))]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {
                "invoice_id": metadata["invoice_id"],
                 "user_id": metadata["user_id"]
            }
            for _ in chunks
        ]
    )
    
def search_similar_chunks(
    embedding,
    user_id,
    invoice_id,
    n_results=3
):

    results = collection.query(
        query_embeddings=[embedding],
        n_results=n_results,
        where={
            "$and": [
                {
                    "user_id": user_id
                },
                {
                    "invoice_id": invoice_id
                }
            ]
        }
    )

    return results