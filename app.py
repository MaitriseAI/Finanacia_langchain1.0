"""
Application Gradio pour le chatbot RAG - Interface ChatGPT-like
Documents préchargés, pas d'upload ni de clé API visible
"""
import os
import gradio as gr
from pathlib import Path
from datetime import datetime
import json

from config.settings import settings
from core.document_loader import DocumentLoader
from core.embeddings import EmbeddingManager
from core.vector_store import VectorStoreManager
from core.rag_agent import RAGAgent


class ConversationLogger:
    """Logger pour sauvegarder les conversations"""
    
    def __init__(self, log_dir: Path = None):
        self.log_dir = log_dir or Path("logs")
        self.log_dir.mkdir(exist_ok=True)
        self.current_session = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_file = self.log_dir / f"session_{self.current_session}.jsonl"
    
    def log_interaction(self, user_message: str, assistant_response: str):
        """Sauvegarde une interaction"""
        interaction = {
            "timestamp": datetime.now().isoformat(),
            "user": user_message,
            "assistant": assistant_response,
            "session": self.current_session
        }
        
        with open(self.session_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(interaction, ensure_ascii=False) + "\n")


class RAGChatbot:
    """Gestionnaire principal du chatbot"""
    
    def __init__(self):
        self.embeddings_manager = None
        self.vector_store_manager = None
        self.rag_agent = None
        self.conversation_logger = ConversationLogger()
        self.is_initialized = False
        self.document_loader = DocumentLoader()
    
    def initialize(self):
        """Initialise le chatbot avec les documents préchargés"""
        print("\n" + "="*60)
        print("🚀 Initialisation du Chatbot RAG")
        print("="*60 + "\n")
        
        # Récupérer la clé API depuis l'environnement
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "❌ OPENAI_API_KEY manquante dans les variables d'environnement!\n"
                "Pour HF Spaces: Ajoutez-la dans Settings > Repository secrets\n"
                "Pour local: Ajoutez-la dans votre fichier .env"
            )
        
        print("✅ Clé API OpenAI détectée")
        
        # Initialisation des composants
        print("🔧 Initialisation des embeddings...")
        self.embeddings_manager = EmbeddingManager(api_key=api_key)
        
        print("🗄️ Initialisation du vector store...")
        self.vector_store_manager = VectorStoreManager(
            embeddings=self.embeddings_manager.embeddings
        )
        
        # Vérifier si des documents sont déjà indexés
        doc_count = self.vector_store_manager.get_collection_count()
        print(f"📊 Documents indexés: {doc_count}")
        
        if doc_count == 0:
            print("\n⚠️ Aucun document indexé. Chargement des documents...")
            self._load_initial_documents()
        else:
            print("✅ Documents déjà indexés, pas besoin de recharger")
        
        print("🤖 Initialisation de l'agent RAG...")
        self.rag_agent = RAGAgent(
            vector_store_manager=self.vector_store_manager,
            api_key=api_key
        )
        
        self.is_initialized = True
        print("\n" + "="*60)
        print("✅ Chatbot prêt à répondre aux questions!")
        print("="*60 + "\n")
    
    def _load_initial_documents(self):
        """Charge les documents initiaux depuis data/documents/"""
        docs_dir = settings.DATA_DIR
        
        # Chercher tous les PDFs
        pdf_files = list(docs_dir.glob("*.pdf"))
        
        if not pdf_files:
            print(f"⚠️ Aucun PDF trouvé dans {docs_dir}")
            print("💡 Ajoutez vos PDFs dans le dossier data/documents/")
            return
        
        print(f"📄 {len(pdf_files)} PDF(s) trouvé(s):")
        for pdf in pdf_files:
            print(f"   - {pdf.name}")
        
        # Traiter chaque PDF
        all_chunks = []
        for pdf_file in pdf_files:
            print(f"\n📖 Traitement de {pdf_file.name}...")
            try:
                chunks = self.document_loader.process_pdf(pdf_file)
                all_chunks.extend(chunks)
                print(f"✅ {len(chunks)} chunks créés")
            except Exception as e:
                print(f"❌ Erreur avec {pdf_file.name}: {e}")
        
        if all_chunks:
            print(f"\n📥 Indexation de {len(all_chunks)} chunks au total...")
            self.vector_store_manager.add_documents(all_chunks)
            print("✅ Indexation terminée!")
        else:
            print("❌ Aucun chunk à indexer")


# Instance globale
chatbot = RAGChatbot()


def respond(message, history):
    """
    Gère la réponse du chatbot
    
    Args:
        message: Message de l'utilisateur
        history: Historique au format Gradio [[user, bot], ...]
        
    Returns:
        Historique mis à jour
    """
    if not chatbot.is_initialized:
        return history + [[message, "⚠️ Le chatbot n'est pas encore initialisé. Veuillez patienter..."]]
    
    # Construire la réponse
    try:
        response = chatbot.rag_agent.query(message)
        
        # Logger l'interaction
        chatbot.conversation_logger.log_interaction(message, response)
        
        # Retourner l'historique mis à jour
        return history + [[message, response]]
        
    except Exception as e:
        error_msg = f"❌ Une erreur s'est produite: {str(e)}"
        print(error_msg)
        return history + [[message, error_msg]]


def get_system_info():
    """Retourne les informations système"""
    if not chatbot.is_initialized:
        return "🔄 Initialisation en cours..."
    
    doc_count = chatbot.vector_store_manager.get_collection_count()
    
    info = f"""
### 📊 Informations du système

- **Documents indexés**: {doc_count} chunks
- **Modèle LLM**: {settings.OPENAI_MODEL}
- **Modèle Embeddings**: {settings.OPENAI_EMBEDDING_MODEL}
- **Base vectorielle**: ChromaDB (persistant)
- **Session**: {chatbot.conversation_logger.current_session}

---

💡 **Conseil**: Posez des questions précises sur le Code Général des Impôts et la Loi de Finance du Cameroun.
"""
    return info


# CSS personnalisé pour une interface moderne
custom_css = """
/* Style général */
.gradio-container {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

/* En-tête */
.header-title {
    text-align: center;
    padding: 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 10px;
    margin-bottom: 20px;
}

/* Zone de chat */
.chatbot {
    border-radius: 10px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

/* Messages */
.message.user {
    background-color: #667eea !important;
    color: white !important;
}

.message.bot {
    background-color: #f0f0f0 !important;
}

/* Input */
.input-box {
    border-radius: 25px !important;
    padding: 12px 20px !important;
}

/* Boutons */
.primary-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    border: none !important;
    color: white !important;
    border-radius: 25px !important;
    padding: 10px 30px !important;
    font-weight: 600 !important;
}

.primary-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

/* Sidebar */
.sidebar {
    background-color: #f8f9fa;
    padding: 20px;
    border-radius: 10px;
}

/* Footer */
.footer {
    text-align: center;
    padding: 20px;
    color: #666;
    font-size: 0.9em;
}
"""


def create_interface():
    """Crée l'interface Gradio moderne"""
    
    with gr.Blocks(
        theme=gr.themes.Soft(
            primary_hue="indigo",
            secondary_hue="purple",
            neutral_hue="slate",
            font=["Segoe UI", "sans-serif"]
        ),
        css=custom_css,
        title="Assistant Fiscal Camerounais",
        analytics_enabled=False
    ) as demo:
        
        # En-tête
        gr.HTML("""
            <div class="header-title">
                <h1>🇨🇲 Assistant Fiscal du Cameroun</h1>
                <p style="margin: 10px 0 0 0; font-size: 1.1em;">
                    Expert en Code Général des Impôts et Loi de Finance
                </p>
            </div>
        """)
        
        with gr.Row():
            # Colonne principale : Chat
            with gr.Column(scale=3):
                chatbot_ui = gr.Chatbot(
                    value=[],
                    height=600,
                    show_copy_button=True,
                    avatar_images=(
                        "https://api.dicebear.com/7.x/avataaars/svg?seed=user",
                        "https://api.dicebear.com/7.x/bottts/svg?seed=assistant"
                    ),
                    bubble_full_width=False,
                    show_label=False,
                    elem_classes="chatbot"
                )
                
                with gr.Row():
                    msg_input = gr.Textbox(
                        placeholder="💬 Posez votre question sur la fiscalité camerounaise...",
                        show_label=False,
                        scale=5,
                        container=False,
                        elem_classes="input-box"
                    )
                    send_btn = gr.Button(
                        "Envoyer",
                        scale=1,
                        variant="primary",
                        elem_classes="primary-btn"
                    )
                
                # Exemples de questions
                gr.Examples(
                    examples=[
                        "Quels sont les taux d'imposition sur le revenu au Cameroun ?",
                        "Comment calculer la TVA ?",
                        "Quelles sont les obligations fiscales des entreprises ?",
                        "Explique-moi les exonérations fiscales",
                        "Quelle est la procédure de déclaration d'impôts ?",
                        "Quelles sont les sanctions pour retard de paiement ?",
                    ],
                    inputs=msg_input,
                    label="💡 Questions fréquentes"
                )
                
                with gr.Row():
                    clear_btn = gr.Button("🗑️ Effacer", size="sm")
                    retry_btn = gr.Button("🔄 Réessayer", size="sm")
            
            # Sidebar : Informations
            with gr.Column(scale=1, elem_classes="sidebar"):
                gr.Markdown("### ℹ️ À propos")
                
                gr.Markdown("""
                Cet assistant vous aide à comprendre et appliquer :
                
                - 📋 **Code Général des Impôts**
                - 💰 **Loi de Finance**
                - 🏢 **Fiscalité des entreprises**
                - 👤 **Fiscalité des particuliers**
                
                ---
                
                ### 🎯 Comment l'utiliser
                
                1. Posez votre question dans le chat
                2. Recevez une réponse précise basée sur les textes officiels
                3. Demandez des clarifications si nécessaire
                
                ---
                
                ### ⚠️ Important
                
                Les réponses sont basées sur les documents officiels indexés. Pour des cas spécifiques, consultez un expert fiscal.
                """)
                
                with gr.Accordion("📊 Statistiques système", open=False):
                    system_info = gr.Markdown(get_system_info())
                    refresh_btn = gr.Button("🔄 Actualiser", size="sm")
        
        # Footer
        gr.HTML("""
            <div class="footer">
                <p>🇨🇲 Développé pour faciliter l'accès à l'information fiscale camerounaise</p>
                <p style="font-size: 0.85em; color: #999;">
                    Powered by LangChain • OpenAI • ChromaDB
                </p>
            </div>
        """)
        
        # Event handlers
        def user_submit(user_message, history):
            """Gère la soumission utilisateur"""
            return "", history + [[user_message, None]]
        
        def bot_respond(history):
            """Gère la réponse du bot"""
            user_message = history[-1][0]
            response = chatbot.rag_agent.query(user_message)
            chatbot.conversation_logger.log_interaction(user_message, response)
            history[-1][1] = response
            return history
        
        # Soumission via Enter ou bouton
        msg_input.submit(
            user_submit,
            [msg_input, chatbot_ui],
            [msg_input, chatbot_ui],
            queue=False
        ).then(
            bot_respond,
            chatbot_ui,
            chatbot_ui
        )
        
        send_btn.click(
            user_submit,
            [msg_input, chatbot_ui],
            [msg_input, chatbot_ui],
            queue=False
        ).then(
            bot_respond,
            chatbot_ui,
            chatbot_ui
        )
        
        # Clear
        clear_btn.click(lambda: None, None, chatbot_ui, queue=False)
        
        # Retry (renvoie le dernier message)
        def retry_last(history):
            if not history:
                return history
            last_user_msg = history[-1][0]
            history = history[:-1]
            return history + [[last_user_msg, None]]
        
        retry_btn.click(
            retry_last,
            chatbot_ui,
            chatbot_ui,
            queue=False
        ).then(
            bot_respond,
            chatbot_ui,
            chatbot_ui
        )
        
        # Refresh stats
        refresh_btn.click(get_system_info, None, system_info)
    
    return demo


# Point d'entrée
if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 Démarrage de l'Assistant Fiscal Camerounais")
    print("="*60 + "\n")
    
    # Initialiser le chatbot
    try:
        chatbot.initialize()
    except Exception as e:
        print(f"❌ Erreur d'initialisation: {e}")
        print("\n💡 Assurez-vous que:")
        print("   1. OPENAI_API_KEY est définie (dans .env ou secrets HF)")
        print("   2. Des PDFs sont présents dans data/documents/")
        exit(1)
    
    # Créer et lancer l'interface
    demo = create_interface()
    
    demo.launch(
        server_name=settings.GRADIO_SERVER_NAME,
        server_port=settings.GRADIO_SERVER_PORT,
        share=False,  # Pas de share ngrok
        show_error=True,
        favicon_path=None
    )