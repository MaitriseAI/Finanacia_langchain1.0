"""
Module de chargement et traitement des documents PDF
"""
from pathlib import Path
from typing import List
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from config.settings import settings


class DocumentLoader:
    """Gestionnaire de chargement et découpage de documents"""
    
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """
        Initialise le loader de documents
        
        Args:
            chunk_size: Taille des chunks (par défaut depuis settings)
            chunk_overlap: Chevauchement entre chunks
        """
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            add_start_index=True,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def load_pdf(self, file_path: str | Path) -> List[Document]:
        """
        Charge un document PDF
        
        Args:
            file_path: Chemin vers le fichier PDF
            
        Returns:
            Liste de documents chargés
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Le fichier {file_path} n'existe pas")
        
        if file_path.suffix.lower() != '.pdf':
            raise ValueError("Seuls les fichiers PDF sont supportés")
        
        print(f"📄 Chargement du PDF: {file_path.name}")
        
        loader = PyPDFLoader(str(file_path))
        documents = loader.load()
        
        print(f"✅ {len(documents)} pages chargées")
        
        return documents
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Découpe les documents en chunks
        
        Args:
            documents: Liste de documents à découper
            
        Returns:
            Liste de chunks
        """
        print(f"✂️  Découpage en chunks (size={self.chunk_size}, overlap={self.chunk_overlap})")
        
        chunks = self.text_splitter.split_documents(documents)
        
        print(f"✅ {len(chunks)} chunks créés")
        
        return chunks
    
    def process_pdf(self, file_path: str | Path) -> List[Document]:
        """
        Charge et découpe un PDF en une seule opération
        
        Args:
            file_path: Chemin vers le fichier PDF
            
        Returns:
            Liste de chunks prêts pour l'indexation
        """
        documents = self.load_pdf(file_path)
        chunks = self.split_documents(documents)
        
        return chunks
    
    def get_document_stats(self, documents: List[Document]) -> dict:
        """
        Obtient des statistiques sur les documents
        
        Args:
            documents: Liste de documents
            
        Returns:
            Dictionnaire de statistiques
        """
        if not documents:
            return {
                "total_docs": 0,
                "total_chars": 0,
                "avg_chars": 0
            }
        
        total_chars = sum(len(doc.page_content) for doc in documents)
        
        return {
            "total_docs": len(documents),
            "total_chars": total_chars,
            "avg_chars": total_chars // len(documents),
            "sources": list(set(doc.metadata.get("source", "unknown") for doc in documents))
        }