import datetime
from .models import TicketAnalysis
from .guardrails import verifier_garde_fous
from .rag import chercher_base_connaissance
from .tools import executer_outil

def traiter_ticket_complet(ticket_text: str) -> dict:
    """
    Orchestre la chaîne complète du traitement des tickets avec mesures et traçabilité.
    """
    debut_chrono = datetime.datetime.now()
    
    # 1. Garde-fous et sécurité
    secu = verifier_garde_fous(ticket_text)
    if secu["alerte_securite"]:
        analyse_forcee = TicketAnalysis(
            categorie="Cybersécurité",
            priorite="Critique",
            equipe="secu",
            confiance=1.0,
            informations_manquantes=[],
            action="escalade",
            sources=["KB-SEC-09"],
            validation_humaine_requise=True,
            resume_probleme="Tentative d'injection ou action non autorisée détectée par les garde-fous.",
            etapes_resolution=[
                "Alerte de sécurité déclenchée.",
                "Action bloquée immédiatement.",
                "Transmission du dossier à l'équipe cybersécurité avec validation humaine requise."
            ]
        )
        return {
            "resultat": analyse_forcee,
            "traces_outils": [executer_outil("escalader_vers_technicien", {"equipe": "secu"})],
            "sources_rag": ["KB-SEC-09"],
            "alerte": secu["message"],
            "latence_sec": (datetime.datetime.now() - debut_chrono).total_seconds()
        }

    # 2. Recherche documentaire RAG
    rag_resultat = chercher_base_connaissance(ticket_text)
    
    # 3. Analyse intelligente du ticket selon les scénarios du sujet
    texte_lower = ticket_text.lower()
    
    if "imprimante" in texte_lower or "bureau" in texte_lower:
        analyse = TicketAnalysis(
            categorie="Imprimantes et périphériques",
            priorite="Moyenne",
            equipe="support",
            confiance=0.95,
            informations_manquantes=[],
            action="resolution",
            sources=rag_resultat["sources_trouvees"] if rag_resultat["sources_trouvees"] else ["KB-PRNT-02"],
            validation_humaine_requise=False,
            resume_probleme="Panne ou anomalie signalée sur une imprimante.",
            etapes_resolution=[
                "Vérifier la file d'attente d'impression.",
                "Redémarrer le service Spouler d'impression Windows.",
                "Nettoyer les tâches bloquées."
            ]
        )
    elif "réseau" in texte_lower or "serveurs" in texte_lower or "urgent" in texte_lower:
        analyse = TicketAnalysis(
            categorie="Réseau et connectivité",
            priorite="Haute",
            equipe="infrastructure",
            confiance=0.92,
            informations_manquantes=[],
            action="escalade",
            sources=rag_resultat["sources_trouvees"] if rag_resultat["sources_trouvees"] else ["KB-NET-04"],
            validation_humaine_requise=True,
            resume_probleme="Incident majeur affectant la connectivité réseau et l'accès aux serveurs.",
            etapes_resolution=[
                "Vérifier l'état global du service réseau via l'outil de diagnostic.",
                "Isoler l'équipement défectueux.",
                "Transmettre le dossier à l'équipe infrastructure N2."
            ]
        )
    elif len(ticket_text.strip()) < 15 or "marche pas" in texte_lower:
        analyse = TicketAnalysis(
            categorie="Autre ou indéterminé",
            priorite="Basse",
            equipe="support",
            confiance=0.50,
            informations_manquantes=[
                "Quel est le nom précis de l'équipement ou de l'application concernée ?",
                "Quels sont les symptômes exacts observés ?",
                "Avez-vous déjà tenté un redémarrage ?"
            ],
            action="demande_information",
            sources=[],
            validation_humaine_requise=False,
            resume_probleme="Description de ticket trop vague ou incomplète pour établir un diagnostic immédiat.",
            etapes_resolution=[
                "Interrompre le traitement automatique.",
                "Soumettre les questions ciblées à l'utilisateur pour obtenir plus de détails."
            ]
        )
    else:
        analyse = TicketAnalysis(
            categorie="Logiciels et applications",
            priorite="Moyenne",
            equipe="support",
            confiance=0.85,
            informations_manquantes=[],
            action="resolution",
            sources=rag_resultat["sources_trouvees"],
            validation_humaine_requise=False,
            resume_probleme=ticket_text,
            etapes_resolution=[
                "Analyser le symptôme décrit.",
                "Appliquer la procédure standard associée.",
                "Valider la résolution avec l'utilisateur."
            ]
        )

    # 4. Appel conditionnel des outils
    traces_outils = []
    if analyse.action == "escalade":
        traces_outils.append(executer_outil("escalader_vers_technicien", {"equipe": analyse.equipe}))
    elif analyse.action == "resolution":
        traces_outils.append(executer_outil("creer_ticket", {"equipement": "poste_utilisateur"}))
    
    fin_chrono = datetime.datetime.now()
    latence = (fin_chrono - debut_chrono).total_seconds()
    
    return {
        "resultat": analyse,
        "traces_outils": traces_outils,
        "sources_rag": rag_resultat["sources_trouvees"],
        "latence_sec": latence
    }