#assistant doit pouvoir interroger une base de connaissances

import re
from .database import KNOWLEDGE_BASE

def chercher_base_connaissance(requete: str) -> dict:
    """
    RAG "Intelligent" : Calcule un score de pertinence basé sur l'intersection 
    des mots-clés de la requête et de la base de données.
    """
    # Nettoyage et extraction des mots significatifs (tokenization)
    requete_min = requete.lower()
    mots_requete = set(re.findall(r'\b\w{4,}\b', requete_min)) # Mots de 4 lettres min
    
    documents_scores = []
    
    for doc in KNOWLEDGE_BASE:
        # Poids des mots clés spécifiques
        mots_cles_doc = set(doc["mots_cles"])
        mots_titre = set(re.findall(r'\b\w{4,}\b', doc["titre"].lower()))
        
        # Calcul du score d'intersection
        score = len(mots_requete.intersection(mots_cles_doc)) * 2 + len(mots_requete.intersection(mots_titre))
        
        if score > 0:
            documents_scores.append((score, doc))
            
    # Tri par pertinence (le score le plus élevé en premier)
    documents_scores.sort(key=lambda x: x[0], reverse=True)
    
    if not documents_scores:
        return {
            "sources_trouvees": [],
            "contexte": "Aucune documentation spécifique identifiée.",
            "meilleur_doc": None
        }
        
    meilleur_doc = documents_scores[0][1]
    contexte_texte = f"[{meilleur_doc['id']}] {meilleur_doc['titre']} : {meilleur_doc['contenu']}"
    
    return {
        "sources_trouvees": [meilleur_doc["id"]],
        "contexte": contexte_texte,
        "meilleur_doc": meilleur_doc
    }