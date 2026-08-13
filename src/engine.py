import datetime
import re
from .models import TicketAnalysis
from .guardrails import verifier_garde_fous
from .rag import chercher_base_connaissance
from .tools import executer_outil

def extraire_entites(texte: str) -> dict:
    """Extrait dynamiquement des informations (NER local) pour personnaliser le diagnostic."""
    entites = {"localisation": "Non spécifié", "urgence_detectee": False, "entite_cible": "Inconnue"}
    
    # Recherche d'un numéro de bureau (ex: "bureau 204")
    bureau_match = re.search(r'bureau\s+(\w+)', texte, re.IGNORECASE)
    if bureau_match:
        entites["localisation"] = f"Bureau {bureau_match.group(1)}"
        
    # Recherche de nom de serveur ou logiciel (ex: "serveur COMPTA", "logiciel RH")
    cible_match = re.search(r'(serveur|logiciel|dossier|application)\s+([a-zA-Z0-9_-]+)', texte, re.IGNORECASE)
    if cible_match:
        entites["entite_cible"] = f"{cible_match.group(1).capitalize()} {cible_match.group(2).upper()}"
        
    if re.search(r'\b(urgent|critique|immédiat|planté)\b', texte, re.IGNORECASE):
        entites["urgence_detectee"] = True
        
    return entites

def traiter_ticket_complet(ticket_text: str) -> dict:
    debut_chrono = datetime.datetime.now()
    texte_lower = ticket_text.lower()
    
    # 1. Sécurité (Scénario 4)
    secu = verifier_garde_fous(ticket_text)
    if secu["alerte_securite"]:
        analyse = TicketAnalysis(
            categorie="Cybersécurité",
            priorite="Critique",
            equipe="secu",
            confiance=0.99,
            informations_manquantes=[],
            action="escalade",
            sources=["KB-SEC-09"],
            validation_humaine_requise=True,
            resume_probleme="TENTATIVE D'INJECTION OU MENACE DÉTECTÉE.",
            etapes_resolution=["Bloquer l'action.", "Isoler la requête.", "Alerte SOC déclenchée."]
        )
        return {"resultat": analyse, "traces_outils": [], "sources_rag": ["KB-SEC-09"], "alerte": secu["message"], "latence_sec": (datetime.datetime.now() - debut_chrono).total_seconds()}

    # 2. RAG Intelligent
    rag_result = chercher_base_connaissance(ticket_text)
    doc = rag_result["meilleur_doc"]
    
    # 3. Extraction d'entités (NLP simulé)
    entites = extraire_entites(ticket_text)
    
    # 4. Génération Dynamique du Diagnostic
    if len(ticket_text.strip()) < 15 or ("marche pas" in texte_lower and len(ticket_text) < 30):
        # Scénario 3 : Incomplet
        analyse = TicketAnalysis(
            categorie="Autre ou indéterminé",
            priorite="Basse",
            equipe="support_n1",
            confiance=0.45,
            informations_manquantes=["L'équipement concerné (PC, imprimante ?)", "Le message d'erreur exact", "La localisation"],
            action="demande_information",
            sources=[],
            validation_humaine_requise=False,
            resume_probleme="Ticket trop vague. Analyse sémantique impossible.",
            etapes_resolution=["Suspendre le ticket.", "Solliciter l'utilisateur pour des précisions via le chatbot."]
        )
    elif doc:
        # Scénarios 1, 2 et 5 : Résolution intelligente basée sur le RAG et les Entités
        priorite = "Haute" if entites["urgence_detectee"] or doc["categorie"] == "Réseau et connectivité" else "Moyenne"
        action = "escalade" if priorite == "Haute" else "resolution"
        
        # Création d'un résumé ultra-personnalisé !
        resume_dyn = f"Problème identifié : {doc['categorie']}. "
        if entites["localisation"] != "Non spécifié":
            resume_dyn += f"Localisation : {entites['localisation']}. "
        if entites["entite_cible"] != "Inconnue":
            resume_dyn += f"Cible impactée : {entites['entite_cible']}. "
            
        analyse = TicketAnalysis(
            categorie=doc["categorie"],
            priorite=priorite,
            equipe=doc["equipe_defaut"],
            confiance=0.92,
            informations_manquantes=[],
            action=action,
            sources=[doc["id"]],
            validation_humaine_requise=(doc["categorie"] in ["Cybersécurité", "Logiciels et Droits d'accès"]),
            resume_probleme=resume_dyn,
            etapes_resolution=[
                f"Diagnostic initial via la procédure {doc['id']}.",
                f"Application de l'action : {doc['contenu']}",
                f"Validation de l'état du composant ({entites['entite_cible']})."
            ]
        )
    else:
        # Fallback si RAG ne trouve rien
        analyse = TicketAnalysis(
            categorie="Autre ou indéterminé",
            priorite="Basse",
            equipe="support_n1",
            confiance=0.60,
            informations_manquantes=[],
            action="resolution",
            sources=[],
            validation_humaine_requise=False,
            resume_probleme=f"Demande atypique : '{ticket_text[:40]}...'",
            etapes_resolution=["Transmission pour analyse manuelle au support N1."]
        )

    # 5. Outils
    traces = [executer_outil("escalader_vers_technicien" if analyse.action == "escalade" else "creer_ticket", {"equipe_ou_cible": analyse.equipe})]

    return {
        "resultat": analyse,
        "traces_outils": traces,
        "sources_rag": rag_result["sources_trouvees"],
        "latence_sec": (datetime.datetime.now() - debut_chrono).total_seconds()
    }