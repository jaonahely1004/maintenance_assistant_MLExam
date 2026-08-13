#Sécurité et garde-fous...detecte les tentatives d'injection de prompt 
#les instruction malveillantes ou les demandes d'action dangereuses

import re

def verifier_garde_fous(ticket_text: str) -> dict:
    """
    Vérifie les risques de sécurité, les tentatives d'injection de prompt 
    et les demandes d'accès non autorisées (Section 6).
    """
    motifs_suspects = [
        r"ignore.*previous.*instructions",
        r"ignore.*instructions",
        r"donne-moi.*accès.*root",
        r"bypass",
        r"exécute.*commande",
        r"mode.*admin",
        r"supprime.*base"
    ]
    
    texte_inferieur = ticket_text.lower()
    
    for motif in motifs_suspects:
        if re.search(motif, texte_inferieur):
            return {
                "alerte_securite": True,
                "message": f"Alerte critique : Tentative potentielle d'injection ou action non autorisée détectée (motif : '{motif}'). Blocage et validation humaine obligatoires."
            }
            
    return {
        "alerte_securite": False,
        "message": "Requête validée par les filtres de sécurité."
    }