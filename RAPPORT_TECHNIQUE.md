# Rapport technique synthétique — Assistant de Maintenance IT

**Projet :** maintenance_assistant_MLExam  
**Date :** Août 2025  
**Version :** 1.0 (prototype)

---

## 1. Vue d'ensemble

Ce prototype implémente un assistant intelligent capable de recevoir des tickets de maintenance IT, de les analyser, de les classifier, de les router vers l'équipe appropriée, et de proposer des actions correctives enrichies par un système RAG (Retrieval-Augmented Generation).

L'objectif est de réduire le temps de triage manuel et d'améliorer la cohérence du routage, tout en fournissant un contexte opérationnel issu d'une base de connaissances interne.

---

## 2. Approche d'analyse et de routage des tickets

### 2.1 Pipeline de traitement

```
Ticket entrant
    → Sanitisation & garde-fous sécurité
    → Classification (catégorie + priorité)
    → Routage vers équipe cible
    → Enrichissement RAG
    → Invocation outils agent
    → Génération réponse & actions
    → Journalisation observabilité
```

### 2.2 Classification

**Méthode retenue :** classification par règles lexicales (keyword scoring).

| Catégorie | Exemples de mots-clés | Équipe cible |
|-----------|----------------------|--------------|
| `hardware` | imprimante, écran, clavier, serveur | Field Service |
| `software` | logiciel, bug, crash, ERP, SAP | IT Support |
| `network` | réseau, VPN, wifi, connexion | Network Ops |
| `access` | compte, mot de passe, MFA, badge | Security |
| `other` | (fallback) | General |

**Priorités** déterminées par un second scoring lexical :
- **Critical** : production arrêtée, incident sécurité, panne totale
- **High** : bloquant, plusieurs utilisateurs, SLA
- **Medium** : dégradé, intermittent (défaut)
- **Low** : mineur, suggestion, cosmétique

**Confiance** calculée comme : `min(0.95, 0.4 + 0.1 × (score_catégorie + score_priorité))`.

### 2.3 Routage

Le routage est **déterministe** : une table de correspondance `catégorie → équipe` associe chaque ticket classifié à une équipe de support. Un SLA est automatiquement assigné selon la priorité :

| Priorité | SLA |
|----------|-----|
| Critical | 2 h |
| High | 8 h |
| Medium | 24 h |
| Low | 72 h |

Une **escalade** est recommandée pour les priorités Critical et High.

### 2.4 Justification du choix

- **Reproductibilité** : résultats identiques pour un même input
- **Traçabilité** : chaque décision est accompagnée d'un raisonnement explicite
- **Autonomie** : fonctionne sans API LLM externe
- **Base d'évaluation** : métriques objectives sur un jeu de tests annoté

**Alternative envisagée :** fine-tuning d'un classifieur ML ou prompt LLM zero-shot. Rejetée pour le prototype en raison du faible volume de données d'entraînement et du besoin de transparence décisionnelle.

---

## 3. Fonctionnement du système RAG

### 3.1 Architecture

```
data/knowledge_base/          ChromaDB (persistant)
  ├── hardware/        →     Collection "maintenance_kb"
  ├── software/              Embeddings all-MiniLM-L6-v2
  ├── network/               Recherche top-k (k=3)
  ├── access/
  └── general/
```

### 3.2 Indexation

Au premier démarrage, tous les fichiers `.md` et `.txt` de `data/knowledge_base/` sont :
1. Lus et découpés (document entier par fichier)
2. Vectorisés via l'embedder par défaut de ChromaDB
3. Stockés avec métadonnées (titre, catégorie, source)

L'index est persistant dans `data/chroma_db/` pour éviter une réindexation à chaque lancement.

### 3.3 Requête

Lors du traitement d'un ticket :
1. Le titre + description forment la requête de recherche
2. ChromaDB retourne les 3 documents les plus proches (distance cosinus)
3. Un score de pertinence est calculé : `1 - distance`
4. Les sources sont injectées dans la réponse et les actions recommandées

### 3.4 Contenu indexé (5 documents)

| Document | Catégorie | Sujet |
|----------|-----------|-------|
| imprimante_panne.md | hardware | Dépannage imprimante |
| vpn_depannage.md | network | Problèmes VPN/MFA |
| erp_crash.md | software | Crash ERP/SAP |
| gestion_acces.md | access | Comptes et mots de passe |
| faq_maintenance.md | general | SLA et bonnes pratiques |

---

## 4. Outils accessibles à l'agent

| Outil | Description | Paramètres |
|-------|-------------|------------|
| `search_knowledge_base` | Recherche sémantique RAG | `query: str` |
| `get_equipment_info` | Infos équipement depuis registre | `equipment_id: str` |
| `check_sla_status` | Vérifie délai SLA restant | `priority: str, hours_elapsed: float` |
| `create_maintenance_log` | Écrit une entrée de journal | `ticket_id: str, action: str` |
| `list_similar_tickets` | Recherche tickets similaires | `query: str` |

Chaque invocation est :
- Validée par les garde-fous (`validate_tool_params`)
- Chronométrée (durée en ms)
- Journalisée dans le système d'observabilité

L'agent invoque automatiquement `search_knowledge_base`, `check_sla_status` et `create_maintenance_log` pour chaque ticket. Si un identifiant équipement (EQ-xxx, SRV-xxx) est détecté dans le texte, `get_equipment_info` est également appelé.

---

## 5. Stratégie d'évaluation

### 5.1 Jeu de tests

- **10 tickets** annotés manuellement dans `data/evaluation/`
- `test_tickets.json` : titre + description
- `ground_truth.json` : catégorie, priorité et équipe attendues

### 5.2 Métriques

| Métrique | Description |
|----------|-----------|
| Précision catégorie | % tickets avec catégorie correcte |
| Précision priorité | % tickets avec priorité correcte |
| Précision routage | % tickets routés vers la bonne équipe |
| Pertinence RAG | % documents retournés dont la catégorie correspond |

### 5.3 Exécution

```bash
python scripts/evaluate.py
```

Le script traite chaque ticket via le pipeline complet, compare aux annotations, et sauvegarde les résultats dans `data/results/evaluation_results.json`. Les résultats sont visualisables dans l'onglet « Résultats d'évaluation » de l'interface Streamlit.

### 5.4 Résultats obtenus

Exécution du 13/08/2026 sur le jeu de 10 tickets :

| Métrique | Résultat |
|----------|----------|
| Précision catégorie | **80 %** |
| Précision priorité | **70 %** |
| Précision routage | **80 %** |
| Pertinence RAG moyenne | **26,4 %** |

**Analyse :** Le classifieur lexical performe bien sur les catégories évidentes (hardware, software) mais confond parfois network/access (ex. TKT-002 VPN classé en access à cause du mot « authentification »). La pertinence RAG est modérée car la base ne contient que 5 documents ; un enrichissement améliorerait significativement ce score.

Détail complet dans `data/results/evaluation_results.json`.

---

## 6. Mécanismes de sécurité

| Mécanisme | Implémentation | Fichier |
|-----------|---------------|---------|
| Sanitisation entrée | Suppression caractères de contrôle, troncature 4000 car. | `guardrails.py` |
| Anti-injection prompt | 10 patterns regex (ignore instructions, jailbreak, script) | `guardrails.py` |
| Masquage PII | Regex email, téléphone, carte bancaire → tokens | `guardrails.py` |
| Validation outils | Schéma paramétrique par outil | `guardrails.py` |
| Détection contenu sensible | Alertes sur mots-clés (password, secret, token) | `guardrails.py` |
| Filtrage sortie | Blocage HTML/script, limite 8000 car. | `guardrails.py` |
| Secrets | Clé API via variable d'environnement (.env) | `.env.example` |
| Journalisation | Traçabilité de chaque décision et blocage | `observability.py` |

En cas de détection d'injection, le ticket est **rejeté** avec un message explicite et un événement `injection_blocked` est journalisé.

---

## 7. Observabilité

### 7.1 Journal structuré

Format JSONL (`logs/agent_journal.jsonl`) avec :
- Horodatage, niveau (INFO/WARNING/ERROR)
- Type d'événement (ticket_processed, tool_*, injection_blocked)
- Identifiant ticket et détails (catégorie, latence, erreurs)

### 7.2 Tableau de bord

Intégré dans l'interface Streamlit (onglet « Observabilité ») :
- Tickets traités, latence moyenne
- Compteurs d'erreurs et injections bloquées
- Graphique des événements par type
- Flux des 30 derniers événements

---

## 8. Limites connues du prototype

1. **Classification lexicale** : ne capture pas le contexte sémantique complexe ; formulations atypiques ou tickets multi-thèmes mal classifiés.
2. **Pas de modèle ML entraîné** : pas de fine-tuning sur un corpus historique réel.
3. **RAG limité** : 5 documents seulement ; pas de chunking avancé ni de re-ranking.
4. **LLM optionnel** : la génération de réponse enrichie nécessite une clé OpenAI ; mode template par défaut.
5. **Registre équipements statique** : JSON local, pas de connexion CMDB réelle.
6. **Pas de boucle de feedback** : pas de mécanisme d'apprentissage depuis les corrections des opérateurs.
7. **Monolangue** : optimisé pour le français avec quelques termes anglais.
8. **Pas de gestion de concurrence** : prototype single-user, pas de file d'attente distribuée.
9. **Embeddings locaux** : qualité inférieure aux modèles cloud pour des domaines très spécialisés.
10. **Évaluation sur 10 cas** : échantillon réduit, non représentatif d'un parc IT réel.

---

## 9. Pistes d'amélioration

- Entraîner un classifieur supervisé (TF-IDF + SVM ou transformer léger) sur un historique réel
- Enrichir la base RAG (procédures, runbooks, tickets résolus)
- Ajouter un re-ranker cross-encoder pour améliorer la pertinence RAG
- Intégrer une CMDB et un ITSM (ServiceNow, GLPI)
- Boucle de feedback opérateur → réentraînement périodique
- Déploiement conteneurisé (Docker) avec authentification

---

## 10. Conclusion

Ce prototype démontre un pipeline complet de traitement de tickets de maintenance : sécurisation, classification, routage, enrichissement RAG, outils agent et observabilité. L'approche par règles lexicales offre transparence et reproductibilité adaptées à un contexte d'évaluation académique, avec une voie d'évolution claire vers des modèles ML et une intégration ITSM en production.
