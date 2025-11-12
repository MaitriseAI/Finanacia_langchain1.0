"""
Fonctions utilitaires pour l'application
"""
from pathlib import Path
from typing import Optional
import shutil


def save_uploaded_file(uploaded_file, destination_dir: Path) -> Optional[Path]:
    """
    Sauvegarde un fichier uploadé
    
    Args:
        uploaded_file: Fichier Gradio uploadé
        destination_dir: Dossier de destination
        
    Returns:
        Chemin du fichier sauvegardé ou None si erreur
    """
    if uploaded_file is None:
        return None
    
    try:
        destination_dir.mkdir(parents=True, exist_ok=True)
        
        # Extraire le nom du fichier
        if hasattr(uploaded_file, 'name'):
            file_path = Path(uploaded_file.name)
        else:
            file_path = Path(uploaded_file)
        
        destination = destination_dir / file_path.name
        
        # Copier le fichier
        if hasattr(uploaded_file, 'name'):
            shutil.copy2(uploaded_file.name, destination)
        else:
            shutil.copy2(uploaded_file, destination)
        
        print(f"✅ Fichier sauvegardé: {destination}")
        return destination
        
    except Exception as e:
        print(f"❌ Erreur lors de la sauvegarde: {e}")
        return None


def format_document_info(stats: dict) -> str:
    """
    Formate les statistiques de documents pour l'affichage
    
    Args:
        stats: Dictionnaire de statistiques
        
    Returns:
        Texte formaté
    """
    if stats["total_docs"] == 0:
        return "Aucun document chargé"
    
    info = f"""📊 **Statistiques du document**
    
- **Documents totaux :** {stats['total_docs']}
- **Caractères totaux :** {stats['total_chars']:,}
- **Moyenne par chunk :** {stats['avg_chars']} caractères
"""
    
    if "sources" in stats and stats["sources"]:
        sources = "\n".join(f"  - {src}" for src in stats["sources"])
        info += f"\n**Sources :**\n{sources}"
    
    return info


def validate_api_key(api_key: str) -> tuple[bool, str]:
    """
    Valide une clé API OpenAI
    
    Args:
        api_key: Clé API à valider
        
    Returns:
        Tuple (valide, message)
    """
    if not api_key:
        return False, "Clé API vide"
    
    if not api_key.startswith("sk-"):
        return False, "Format de clé API invalide (doit commencer par 'sk-')"
    
    if len(api_key) < 20:
        return False, "Clé API trop courte"
    
    return True, "Clé API valide"


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Tronque un texte avec ellipse
    
    Args:
        text: Texte à tronquer
        max_length: Longueur maximale
        
    Returns:
        Texte tronqué
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."


def create_env_template():
    """Crée un fichier .env.example"""
    template = """# OpenAI API Key (obligatoire)
OPENAI_API_KEY=sk-your-openai-api-key-here

# Modèles OpenAI
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-large

# LangSmith (optionnel, pour le monitoring)
LANGSMITH_API_KEY=
LANGSMITH_TRACING=false
LANGSMITH_PROJECT=rag-chatbot

# Configuration RAG
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
RETRIEVAL_K=3

# ChromaDB
CHROMA_COLLECTION_NAME=document_collection
"""
    
    env_example_path = Path(".env.example")
    env_example_path.write_text(template)
    print("✅ Fichier .env.example créé")