from uuid import uuid5, NAMESPACE_URL

from app.vectorstore.base import VectorStoreProvider
from app.embeddings.similarity import cosine_similarity


class MockVectorStoreProvider(VectorStoreProvider):

    def __init__(self):
        self.points = {}

    def upsert(
        self,
        tenant_id,
        document_id,
        vector,
        text,
        classification,
    ):

        point_id = str(
            uuid5(
                NAMESPACE_URL,
                f"{tenant_id}/{document_id}",
            )
        )

        self.points[point_id] = {
            "id": point_id,
            "tenant_id": tenant_id,
            "document_id": document_id,
            "vector": list(vector),
            "text": text,
            "classification": classification,
        }

        return point_id

    def search(self, tenant_id, vector, limit):

        results = []

        for point in self.points.values():

            if point["tenant_id"] != tenant_id:
                continue

            results.append({
                "id": point["id"],
                "tenant_id": point["tenant_id"],
                "document_id": point["document_id"],
                "text": point["text"],
                "classification": point["classification"],
                "score": cosine_similarity(
                    vector,
                    point["vector"],
                ),
            })

        results.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        return results[:limit]
