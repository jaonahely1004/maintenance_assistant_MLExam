#Outils de l'agent

import datetime

def executer_outil(nom_outil: str, parametres: dict) -> dict:
    """
    Exécute et trace les outils du service informatique (Section 3.4).
    Chaque appel est enregistré avec timestamp, paramètres et statut.
    """
    timestamp = datetime.datetime.now().isoformat()
    
    if nom_outil == "creer_ticket":
        ticket_id = "TICK-2026-42"
        resultat = {"statut": "succes", "message": f"Ticket {ticket_id} créé avec succès.", "ticket_id": ticket_id}
    elif nom_outil == "escalader_vers_technicien":
        equipe_cible = parametres.get("equipe", "support_n2")
        resultat = {"statut": "succes", "message": f"Dossier escaladé vers l'équipe : {equipe_cible}."}
    elif nom_outil == "verifier_etat_service":
        service = parametres.get("service", "reseau")
        resultat = {"statut": "succes", "message": f"Le service '{service}' est actuellement opérationnel."}
    elif nom_outil == "consulter_equipement":
        equipement = parametres.get("equipement", "poste_inconnu")
        resultat = {"statut": "succes", "message": f"Informations récupérées pour l'équipement {equipement}."}
    else:
        resultat = {"statut": "erreur", "message": f"Outil '{nom_outil}' non reconnu."}
        
    return {
        "timestamp": timestamp,
        "outil": nom_outil,
        "parametres": parametres,
        "resultat": resultat
    }