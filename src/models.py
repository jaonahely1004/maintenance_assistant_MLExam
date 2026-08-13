#définit le schéma de sortie structurée
from pydantic import BaseModel, Field
from typing import List, Optional

class TicketAnalysis(BaseModel):
    categorie: str = Field(description="Catégorie de l'incident (ex: Réseau et connectivité, Matériel informatique, etc.)")
    priorite: str = Field(description="Niveau de priorité : Basse, Moyenne, Haute, Critique")
    equipe: str = Field(description="Équipe assignée : support, infrastructure, secu, etc.")
    confiance: float = Field(description="Indice de confiance du modèle entre 0.0 et 1.0")
    informations_manquantes: List[str] = Field(description="Liste des informations manquantes pour poser des questions ciblées")
    action: str = Field(description="Décision finale : resolution, demande_information, ou escalade")
    sources: List[str] = Field(description="Liste des identifiants de documents de la base de connaissances (ex: KB-NET-04)")
    validation_humaine_requise: bool = Field(description="True si une action sensible ou critique nécessite un contrôle humain")
    resume_probleme: str = Field(description="Résumé synthétique du problème soumis")
    etapes_resolution: List[str] = Field(description="Étapes détaillées du diagnostic ou de la résolution")