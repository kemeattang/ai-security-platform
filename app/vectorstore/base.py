from abc import ABC, abstractmethod


class VectorStoreError(RuntimeError):
    pass


class VectorStoreProvider(ABC):

    @abstractmethod
    def upsert(
        self,
        tenant_id: str,
        document_id: str,
        vector: list[float],
        text: str,
        classification: str,
    ) -> str:
        pass

    @abstractmethod
    def search(
        self,
        tenant_id: str,
        vector: list[float],
        limit: int,
    ) -> list[dict]:
        pass
