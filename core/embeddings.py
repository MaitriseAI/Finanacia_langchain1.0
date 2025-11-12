"""
Module de gestion des embeddings OpenAI
"""
from langchain_openai import OpenAIEmbeddings
from config.settings import settings


class EmbeddingManager:
    """Gestionnaire d'embeddings OpenAI"""
    
    def __init__(self, api_key: str = None, model: str = None):
        """
        Initialise le gestionnaire d'embeddings
        
        Args:
            api_key: Clé API OpenAI (par défaut depuis settings)
            model: Modèle d'embedding à utiliser
        """
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model = model or settings.OPENAI_EMBEDDING_MODEL
        
        if not self.api_key:
            raise ValueError(
                "Clé API OpenAI manquante. "
                "Définissez OPENAI_API_KEY dans .env ou passez-la au constructeur"
            )
        
        self._embeddings = None
    
    @property
    def embeddings(self) -> OpenAIEmbeddings:
        """Retourne l'instance d'embeddings (lazy loading)"""
        if self._embeddings is None:
            print(f"🔧 Initialisation des embeddings: {self.model}")
            self._embeddings = OpenAIEmbeddings(
                api_key=self.api_key,
                model=self.model
            )
        return self._embeddings
    
    def embed_query(self, text: str) -> list[float]:
        """
        Génère l'embedding d'un texte
        
        Args:
            text: Texte à embedder
            
        Returns:
            Vecteur d'embedding
        """
        return self.embeddings.embed_query(text)
    
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """
        Génère les embeddings de plusieurs textes
        
        Args:
            texts: Liste de textes
            
        Returns:
            Liste de vecteurs d'embedding
        """
        return self.embeddings.embed_documents(texts)