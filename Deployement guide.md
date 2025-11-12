# 🚀 Guide de Déploiement - RAG Chatbot

## 📍 Option 1 : Déploiement sur Hugging Face Spaces (Recommandé)

Hugging Face Spaces offre un hébergement **GRATUIT et PERMANENT** pour les applications Gradio.

### Étape par étape :

#### 1. Créer un compte Hugging Face
- Allez sur [huggingface.co](https://huggingface.co)
- Créez un compte gratuit

#### 2. Créer un nouveau Space
- Cliquez sur votre profil → **"New Space"**
- Configurations :
  - **Owner** : Votre compte
  - **Space name** : `rag-chatbot` (ou votre choix)
  - **License** : Apache 2.0
  - **Select the Space SDK** : **Gradio**
  - **Space hardware** : CPU basic (gratuit)
  - **Visibility** : Public

#### 3. Cloner le repository localement

```bash
# Cloner votre Space
git clone https://huggingface.co/spaces/VOTRE_USERNAME/rag-chatbot
cd rag-chatbot

# Copier tous les fichiers du projet dans ce dossier
```

#### 4. Créer la structure du projet

```
rag-chatbot/
├── app.py
├── requirements.txt
├── README.md
├── config/
│   ├── __init__.py
│   └── settings.py
├── core/
│   ├── __init__.py
│   ├── document_loader.py
│   ├── embeddings.py
│   ├── vector_store.py
│   └── rag_agent.py
├── utils/
│   ├── __init__.py
│   └── helpers.py
└── data/
    ├── documents/.gitkeep
    └── chroma_db/.gitkeep
```

**Important** : Créez des fichiers `__init__.py` vides dans chaque dossier Python !

#### 5. Ajouter les fichiers au Git

```bash
git add .
git commit -m "Initial commit: RAG Chatbot"
git push
```

#### 6. Configurer les Secrets (Clé API)

🔐 **NE JAMAIS commiter votre clé API dans le code !**

Dans votre Space sur HuggingFace :
1. Allez dans **Settings** → **Repository secrets**
2. Cliquez sur **"New secret"**
3. Name : `OPENAI_API_KEY`
4. Value : Votre clé OpenAI (`sk-...`)
5. Cliquez sur **"Add secret"**

#### 7. Modifier app.py pour utiliser les secrets HF

Ajoutez en haut de `app.py` :

```python
import os

# Pour Hugging Face Spaces
if "SPACE_ID" in os.environ:
    # On est sur HF Spaces
    hf_token = os.environ.get("OPENAI_API_KEY", "")
    if hf_token:
        os.environ["OPENAI_API_KEY"] = hf_token
        print("✅ Clé API chargée depuis les secrets HF")
```

#### 8. Attendre le déploiement

- Le Space va automatiquement installer les dépendances
- Le build prend ~2-5 minutes
- Une fois prêt, vous verrez votre app !

#### 9. Partager votre lien

Votre chatbot sera disponible à :
```
https://huggingface.co/spaces/VOTRE_USERNAME/rag-chatbot
```

🎉 **C'est permanent et gratuit !**

---

## 📍 Option 2 : Déploiement Local

### Installation

```bash
# Cloner le projet
git clone <votre-repo>
cd rag-chatbot

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditez .env et ajoutez votre OPENAI_API_KEY
```

### Lancement

```bash
python app.py
```

L'application sera accessible sur : `http://localhost:7860`

---

## 📍 Option 3 : Déploiement sur Render.com

### Étapes :

1. Créez un compte sur [render.com](https://render.com)
2. **New** → **Web Service**
3. Connectez votre repository GitHub
4. Configuration :
   - **Name** : rag-chatbot
   - **Environment** : Python 3
   - **Build Command** : `pip install -r requirements.txt`
   - **Start Command** : `python app.py`
5. **Environment Variables** :
   - Ajoutez `OPENAI_API_KEY` avec votre clé
6. Deploy !

---

## 📍 Option 4 : Docker

### Créer un Dockerfile

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Installer les dépendances système
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copier les requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier l'application
COPY . .

# Créer les dossiers nécessaires
RUN mkdir -p data/documents data/chroma_db

# Port
EXPOSE 7860

# Lancer l'app
CMD ["python", "app.py"]
```

### Build et Run

```bash
# Build
docker build -t rag-chatbot .

# Run
docker run -p 7860:7860 \
  -e OPENAI_API_KEY=sk-votre-clé \
  -v $(pwd)/data:/app/data \
  rag-chatbot
```

---

## 🔧 Configuration avancée

### Pour production

Dans `config/settings.py`, modifiez :

```python
# Gradio
GRADIO_SHARE=False  # Désactiver le partage ngrok
GRADIO_SERVER_NAME="0.0.0.0"
GRADIO_SERVER_PORT=7860
```

### Pour activer LangSmith (monitoring)

Dans votre `.env` :

```bash
LANGSMITH_API_KEY=votre-clé-langsmith
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=rag-chatbot
```

---

## 🐛 Résolution de problèmes

### Erreur : "No module named 'config'"

**Solution** : Assurez-vous d'avoir des fichiers `__init__.py` dans tous les dossiers :

```bash
touch config/__init__.py
touch core/__init__.py
touch utils/__init__.py
```

### Erreur : "OPENAI_API_KEY not found"

**Solution** : 
1. Vérifiez que la clé est dans les secrets HF
2. Ou dans votre `.env` local
3. Redémarrez l'application

### Build échoue sur HF Spaces

**Solution** :
1. Vérifiez que `requirements.txt` est à la racine
2. Supprimez les versions trop spécifiques
3. Regardez les logs de build dans l'onglet "Logs"

### ChromaDB ne persiste pas

**Solution** : Sur HF Spaces, utilisez les Persistent Volumes :
- Settings → Storage → Add Persistent Volume
- Mount path : `/app/data`

---

## 📊 Monitoring

Une fois déployé, vous pouvez :

1. **LangSmith** : Voir les traces d'exécution
2. **HF Spaces Analytics** : Voir les statistiques d'usage
3. **Logs** : Débugger les erreurs

---

## 🎯 Checklist de déploiement

- [ ] Tous les fichiers `__init__.py` créés
- [ ] `requirements.txt` à jour
- [ ] `.env.example` présent (sans les vraies clés)
- [ ] `.gitignore` configuré
- [ ] README.md complet
- [ ] Clé API en secret (jamais dans le code)
- [ ] Tests locaux réussis
- [ ] Git push effectué
- [ ] Build HF Spaces réussi
- [ ] Application accessible en ligne

---

## 🌟 Améliorations futures

- [ ] Support multi-fichiers
- [ ] Markdown support
- [ ] Authentification utilisateur
- [ ] Historique persistant
- [ ] Export des conversations
- [ ] Support multilingue

---

**Besoin d'aide ?** Ouvrez une issue sur GitHub !