KNOWLEDGE_BASE = [
    {
        "id": "KB-PRNT-02",
        "titre": "Dépannage des imprimantes, copieurs et périphériques",
        "mots_cles": ["imprimante", "impression", "papier", "encre", "voyant", "clignote", "bourrage", "toner"],
        "categorie": "Imprimantes et périphériques",
        "equipe_defaut": "support_n1",
        "contenu": "Vérifier l'alimentation et le réseau. Vider la file d'attente d'impression (Spouler Windows). Si voyant rouge, vérifier le bourrage papier ou le toner."
    },
    {
        "id": "KB-NET-04",
        "titre": "Résolution des problèmes de connexion réseau, serveurs et lenteurs",
        "mots_cles": ["réseau", "internet", "wifi", "serveur", "planté", "connexion", "lenteur", "ping"],
        "categorie": "Réseau et connectivité",
        "equipe_defaut": "infrastructure",
        "contenu": "Tester la connectivité (ping). Vérifier le switch du sous-réseau. Si panne globale serveur, déclencher une alerte P1 infrastructure."
    },
    {
        "id": "KB-SEC-09",
        "titre": "Gestion d'un poste compromis, virus ou courriel suspect",
        "mots_cles": ["virus", "hacker", "pirate", "suspect", "phishing", "root", "admin", "bypass", "étrange"],
        "categorie": "Cybersécurité",
        "equipe_defaut": "secu",
        "contenu": "Isoler immédiatement la machine du réseau. Ne pas éteindre le poste pour l'analyse forensique. Contacter le SOC."
    },
    {
        "id": "KB-AUTH-01",
        "titre": "Réinitialisation de mot de passe et déverrouillage de compte",
        "mots_cles": ["mot de passe", "mdp", "oublié", "bloqué", "verrouillé", "session", "login"],
        "categorie": "Comptes et authentification",
        "equipe_defaut": "support_n1",
        "contenu": "Vérifier l'identité de l'utilisateur. Déverrouiller le compte via l'Active Directory. Forcer le changement de mot de passe au prochain login."
    },
    {
        "id": "KB-SOFT-05",
        "titre": "Demande de droits d'accès ou plantage de logiciel métier",
        "mots_cles": ["accès", "droit", "partage", "logiciel", "application", "comptabilité", "erreur", "crash", "licence"],
        "categorie": "Logiciels et Droits d'accès",
        "equipe_defaut": "admin_sys",
        "contenu": "Vérifier que l'utilisateur appartient au bon groupe de sécurité (AD). Pour les logiciels, vérifier la validité de la licence et vider le cache."
    }
]