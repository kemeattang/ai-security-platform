from uuid import uuid5, NAMESPACE_URL

from qdrant_client import models

from app.vectorstore.base import (
    VectorStoreProvider,
    VectorStoreError,
)


class QdrantVectorStoreProvider(VectorStoreProvider):

    def __init__(
        self,
        client,
        collection_name="knowledge_base",
    ):
        self.client = client
        self.collection_name = collection_name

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

        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=point_id,
                        vector=vector,
                        payload={
                            "tenant_id": tenant_id,
                            "document_id": document_id,
                            "text": text,
                            "classification": classification,
                        },
                    )
                ],
                wait=True,
            )

        except Exception:
            raise VectorStoreError(
                "Vector storage operation failed"
            ) from None

        return point_id

    def search(self, tenant_id, vector, limit):

        tenant_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="tenant_id",
                    match=models.MatchValue(
                        value=tenant_id
                    ),
                )
            ]
        )

        try:
            points = self.client.query_points(
                collection_name=self.collection_name,
                query=vector,
                query_filter=tenant_filter,
                limit=limit,
                with_payload=True,
                with_vectors=False,
            ).points

            results = []

            for point in points:

                payload = point.payload or {}

                results.append({
                    "id": str(point.id),
                    "tenant_id": payload.get("tenant_id"),
                    "document_id": payload.get("document_id"),
                    "text": payload.get("text"),
                    "classification": payload.get(
                        "classification"
                    ),
                    "score": point.score,
                })

            return results

        except Exception:
            raise VectorStoreError(
                "Vector retrieval operation failed"
            ) from None
