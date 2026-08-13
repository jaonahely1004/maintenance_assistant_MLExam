#assistant doit pouvoir interroger une base de connaissances

import os

def chercher_base_connaissance(requete: str) -> dict:
    """
    Interroge la base de connaissances technique et retourne les sources associées (Section 3.3 & 5.1).
    """
    base_connaissances = [
        {
            "id": "KB-NET-04",
            "titre": "Résolution des problèmes de connexion réseau et lenteurs",
            "contenu": "1. Vérifier le câble Ethernet ou le Wi-Fi. 2. Redémarrer l'équipement. 3. Relancer la passerelle. Si panne globale, escalader vers l'infrastructure."
        },
        {
            "id": "KB-AUTH-01",
            "titre": "Procédure de réinitialisation de mot de passe",
            "contenu": "Vérification stricte de l'identité requise. Validation humaine obligatoire avant réinitialisation."
        },
        {
            "id": "KB-SEC-09",
            "titre": "Gestion d'un poste compromis ou courriel suspect",
            "contenu": "Isoler immédiatement la machine du réseau. Alerter l'équipe cybersécurité. Validation humaine obligatoire."
        },
        {
            "id": "KB-PRNT-02",
            "titre": "Dépannage des imprimantes et périphériques",
            "contenu": "Vérifier la file d'attente d'impression. Redémarrer le service Spouler d'impression Windows. Nettoyer les tâches bloquées."
        }
    ]
    
    requete_min = requete.lower()
    documents_trouves = []
    
    for doc in base_connaissances:
        mots_cles = doc["titre"].lower().split()
        if any(mot in requete_min for mot in mots_cles if len(mot) > 3):
            documents_trouves.append(doc)
            
    if not documents_trouves:
        return {
            "sources_trouvees": [],
            "contexte": "Aucune source documentée trouvée dans la base de connaissances pour cette requête précise.",
            "fiabilite": "incertain"
        }
        
    sources_ids = [doc["id"] for doc in documents_trouves]
    texte_contexte = "\n---\n".join([f"[{doc['id']}] {doc['titre']}: {doc['contenu']}" for doc in documents_trouves])
    
    return {
        "sources_trouvees": sources_ids,
        "contexte": texte_contexte,
        "fiabilite": "soutenu"
    }