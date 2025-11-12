"""
Module de gestion du vector store ChromaDB
"""
from typing import List, Optional
from pathlib import Path
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from config.settings import settings


class VectorStoreManager:
    """Gestionnaire du vector store ChromaDB"""
    
    def __init__(
        self,
        embeddings: Embeddings,
        persist_directory: str | Path = None,
        collection_name: str = None
    ):
        """
        Initialise le gestionnaire de vector store
        
        Args:
            embeddings: Instance d'embeddings
            persist_directory: Dossier de persistance ChromaDB
            collection_name: Nom de la collection
        """
        self.embeddings = embeddings
        self.persist_directory = str(persist_directory or settings.CHROMA_DIR)
        self.collection_name = collection_name or settings.CHROMA_COLLECTION_NAME
        
        self._vector_store = None
    
    @property
    def vector_store(self) -> Chroma:
        """Retourne l'instance de vector store (lazy loading)"""
        if self._vector_store is None:
            print(f"🗄️  Initialisation de ChromaDB: {self.collection_name}")
            self._vector_store = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory
            )
            print(f"✅ Vector store prêt ({self.get_collection_count()} documents)")
        return self._vector_store
    
    def add_documents(self, documents: List[Document], batch_size: int = 100) -> List[str]:
        """
        Ajoute des documents au vector store par batch
        
        Args:
            documents: Liste de documents à ajouter
            batch_size: Taille des batchs pour l'indexation
            
        Returns:
            Liste des IDs des documents ajoutés
        """
        if not documents:
            print("⚠️  Aucun document à ajouter")
            return []
        
        print(f"📥 Indexation de {len(documents)} documents...")
        
        all_ids = []
        
        # Traitement par batch pour éviter les timeouts
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            batch_num = (i // batch_size) + 1
            total_batches = (len(documents) + batch_size - 1) // batch_size
            
            print(f"   Batch {batch_num}/{total_batches} ({len(batch)} docs)...")
            
            ids = self.vector_store.add_documents(documents=batch)
            all_ids.extend(ids)
        
        print(f"✅ {len(all_ids)} documents indexés avec succès")
        
        return all_ids
    
    def similarity_search(
        self,
        query: str,
        k: int = None,
        filter: dict = None
    ) -> List[Document]:
        """
        Recherche par similarité
        
        Args:
            query: Requête de recherche
            k: Nombre de résultats à retourner
            filter: Filtres de métadonnées
            
        Returns:
            Liste de documents pertinents
        """
        k = k or settings.RETRIEVAL_K
        
        return self.vector_store.similarity_search(
            query=query,
            k=k,
            filter=filter
        )
    
    def similarity_search_with_score(
        self,
        query: str,
        k: int = None,
        filter: dict = None
    ) -> List[tuple[Document, float]]:
        """
        Recherche par similarité avec scores
        
        Args:
            query: Requête de recherche
            k: Nombre de résultats
            filter: Filtres de métadonnées
            
        Returns:
            Liste de tuples (document, score)
        """
        k = k or settings.RETRIEVAL_K
        
        return self.vector_store.similarity_search_with_score(
            query=query,
            k=k,
            filter=filter
        )
    
    def get_collection_count(self) -> int:
        """
        Retourne le nombre de documents dans la collection
        
        Returns:
            Nombre de documents
        """
        try:
            collection = self.vector_store._collection
            return collection.count()
        except Exception as e:
            print(f"⚠️  Erreur lors du comptage: {e}")
            return 0
    
    def delete_collection(self):
        """Supprime la collection (utile pour réinitialiser)"""
        print(f"🗑️  Suppression de la collection: {self.collection_name}")
        
        try:
            self.vector_store.delete_collection()
            self._vector_store = None
            print("✅ Collection supprimée")
        except Exception as e:
            print(f"❌ Erreur lors de la suppression: {e}")
    
    def is_empty(self) -> bool:
        """Vérifie si la collection est vide"""
        return self.get_collection_count() == 0