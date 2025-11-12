# 📚 RAG Chatbot - Assistant Documents Intelligent

Un chatbot RAG (Retrieval Augmented Generation) professionnel qui permet de poser des questions sur vos documents PDF.

## 🚀 Fonctionnalités

- ✅ **Upload de PDF** et indexation automatique
- ✅ **Questions-réponses** intelligentes basées sur le contenu
- ✅ **Streaming** des réponses en temps réel
- ✅ **Stockage persistant** avec ChromaDB
- ✅ **Architecture modulaire** suivant les meilleures pratiques

## 🛠️ Technologies

- **LangChain** : Framework RAG
- **OpenAI GPT-4** : Modèle de langage
- **ChromaDB** : Base de données vectorielle
- **Gradio** : Interface utilisateur
- **PyPDF** : Traitement des PDF

## 📋 Utilisation

1. **Entrez votre clé API OpenAI** (commence par `sk-`)
2. **Uploadez un document PDF**
3. **Cliquez sur "Indexer le document"**
4. **Posez vos questions** dans le chat !

## 🔐 Confidentialité

- Votre clé API n'est jamais stockée
- Les documents sont traités localement
- Aucune donnée n'est partagée

## ⚙️ Configuration requise

- Clé API OpenAI valide
- Documents PDF (format standard)

## 📦 Installation locale

```bash
git clone <votre-repo>
cd rag-chatbot
pip install -r requirements.txt
python app.py
```

## 🌟 Déploiement sur Hugging Face Spaces

1. Créez un nouveau Space
2. Sélectionnez **Gradio** comme SDK
3. Uploadez tous les fichiers
4. Ajoutez votre `OPENAI_API_KEY` dans les Secrets
5. Le Space se déploie automatiquement !

## 📝 Structure du projet

```
rag-chatbot/
├── app.py                    # Application Gradio
├── requirements.txt          # Dépendances
├── config/
│   └── settings.py          # Configuration
├── core/
│   ├── document_loader.py   # Chargement PDF
│   ├── embeddings.py        # Embeddings OpenAI
│   ├── vector_store.py      # ChromaDB
│   └── rag_agent.py         # Agent RAG
├── utils/
│   └── helpers.py           # Utilitaires
└── data/
    ├── documents/           # PDFs uploadés
    └── chroma_db/          # Base vectorielle
```

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une PR.

## 📄 Licence

MIT License

---

Développé avec ❤️ par [Votre nom]