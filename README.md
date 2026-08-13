# maintenance_assistant_MLExam

lien: https://groupehelymaintenancessistanceia.streamlit.app/

Prototype d'agent intelligent pour l'analyse, la classification et le routage automatique des tickets de maintenance IT, enrichi par un système RAG (Retrieval-Augmented Generation).

## Contenu du dépôt

| Élément | Emplacement |
|---------|-------------|
| Code source | `src/` |
| Lancement application | `run.sh` ou `streamlit run app.py` |
| Interface de démonstration | `app.py` (Streamlit) |
| Rapport technique | `docs/RAPPORT_TECHNIQUE.md` |
| Jeu de tests | `data/evaluation/test_tickets.json` + `ground_truth.json` |
| Résultats d'évaluation | `data/results/evaluation_results.json` |
| Observabilité | Onglet « Observabilité » dans l'app + `logs/agent_journal.jsonl` |
| Base de connaissances RAG | `data/knowledge_base/` |

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Interface Streamlit (app.py)              │
│   [Démonstration] [Observabilité] [Évaluation] [Outils]     │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   MaintenanceAgent (engine.py)                 │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────┐ │
│  │ Guardrails  │  │   Router     │  │   Agent Toolkit     │ │
│  │ (sécurité)  │  │ (classifier) │  │   (5 outils)        │ │
│  └─────────────┘  └──────────────┘  └──────────┬──────────┘ │
│                                                   │            │
│  ┌────────────────────────────────────────────────▼────────┐ │
│  │              KnowledgeBase RAG (ChromaDB)                │ │
│  │         data/knowledge_base/ → embeddings → recherche    │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Choix techniques

### Classification et routage
Approche **hybride par règles lexicales** : scoring de mots-clés par catégorie (hardware, software, network, access) et priorité (low → critical). Le routage est déterministe via une table de correspondance catégorie → équipe, avec SLA associé. Ce choix garantit traçabilité, reproductibilité et fonctionnement sans API externe.

### Système RAG
- **ChromaDB** en stockage vectoriel persistant (`data/chroma_db/`)
- Indexation automatique des documents Markdown/TXT de `data/knowledge_base/`
- Embeddings par défaut de ChromaDB (all-MiniLM-L6-v2)
- Recherche sémantique top-3 injectée dans la réponse et les actions recommandées

### Agent et outils
L'agent orchestre 5 outils :
1. `search_knowledge_base` — recherche RAG
2. `get_equipment_info` — registre équipements
3. `check_sla_status` — vérification SLA
4. `create_maintenance_log` — journalisation actions
5. `list_similar_tickets` — recherche historique

Mode **LLM optionnel** (OpenAI) si `OPENAI_API_KEY` est configurée ; sinon réponse par template structuré.

### Sécurité
- Sanitisation et troncature des entrées (`guardrails.py`)
- Détection d'injection de prompt
- Masquage PII (email, téléphone, carte bancaire)
- Validation des paramètres d'outils
- Filtrage des sorties

### Observabilité
Journal structuré JSONL (`logs/agent_journal.jsonl`) avec métriques agrégées exposées dans l'interface Streamlit : tickets traités, latence, erreurs, injections bloquées.

## Installation

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optionnel : OPENAI_API_KEY
```

## Lancement

```bash
chmod +x run.sh
./run.sh
```

Ou directement :

```bash
streamlit run app.py
```

L'interface est accessible sur **http://localhost:8501**.

## Évaluation

```bash
python scripts/evaluate.py
```

Résultats sauvegardés dans `data/results/evaluation_results.json` et visualisables dans l'onglet « Résultats d'évaluation ».

## Structure du projet

```
maintenance_assistant_MLExam/
├── app.py                      # Interface Streamlit
├── run.sh                      # Script de lancement
├── requirements.txt
├── README.md
├── docs/
│   └── RAPPORT_TECHNIQUE.md    # Rapport synthétique complet
├── src/
│   ├── engine.py               # Moteur agent
│   ├── router.py               # Classification & routage
│   ├── rag.py                  # Système RAG ChromaDB
│   ├── tools.py                # Outils agent
│   ├── guardrails.py           # Sécurité
│   ├── observability.py        # Journal & métriques
│   └── models.py               # Modèles Pydantic
├── scripts/
│   └── evaluate.py             # Script d'évaluation
├── data/
│   ├── knowledge_base/         # Documents RAG
│   ├── evaluation/             # Jeu de tests + vérité terrain
│   ├── results/                # Résultats d'évaluation
│   └── equipment_registry.json
└── logs/                       # Journaux runtime (généré)
```

## Limites connues

Voir le rapport technique (`docs/RAPPORT_TECHNIQUE.md`) pour le détail. En résumé :
- Classification lexicale limitée sur des formulations atypiques
- Pas de modèle fine-tuné dédié
- RAG dépendant de la qualité/couverture de la base documentaire
- LLM externe optionnel (coût, latence, dépendance réseau)
>>>>>>> 3b795e3 (readme and rapport)
