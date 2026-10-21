"""
app_dictionary.py — Dictionnaire d'exclusions par application.

Définit, PAR APPLICATION (identifiée par mots-clés dans le nom du projet
compose ou du bind mount), les sous-répertoires recréables à exclure
d'une sauvegarde. Les patterns sont RELATIFS au bind mount (chemin
conteneur), jamais des chemins hôtes — arkbackup reste générique.

Source : dictionnaire de la communauté + vérification docs officielles.
Pour ajouter une app : ajouter une entrée à APP_EXCLUDES.
"""

# Patterns relatifs au bind mount racine de l'application.
# Les patterns sont normalisés (le trailing /** est retiré) au moment
# de l'injection dans tar --exclude.
APP_EXCLUDES = {
    "jellyfin": [
        "data/trickplay",       # images preview de scrubbing (tâche planifiée)
        "data/metadata",        # rétéléchargé par TMDb/TVDB au rescan
        "data/backups",         # backups natifs (redondants avec arkbackup)
        "cache",                # images by_URL + transcodes
        "log",
        ".cache",
        ".aspnet",
    ],
    "plex": [
        "Library/Application Support/Plex Media Server/Cache",
        "Library/Application Support/Plex Media Server/Media",        # previews intros
        "Library/Application Support/Plex Media Server/Metadata",     # rétéléchargé par les agents
        "Library/Application Support/Plex Media Server/Logs",
        "Library/Application Support/Plex Media Server/Crash Reports",
        "Library/Application Support/Plex Media Server/Drivers",
        "Library/Application Support/Plex Media Server/Codecs",
        "Library/Application Support/Plex Media Server/Scanners",
        "Library/Application Support/Plex Media Server/Plug-ins",     # .bundles téléchargés
    ],
    # *arr — famille Servarr : tout sauver sauf covers/backups internes/logs.
    # Le backup zip interne ne suffit pas (rétention limitée, restore via UI).
    "radarr": ["MediaCover", "Backups", "logs"],
    "readarr": ["MediaCover", "Backups", "logs"],
    "sonarr": ["MediaCover", "Backups", "logs"],
    "lidarr": ["MediaCover", "Backups", "logs"],
    "prowlarr": ["Backups", "logs"],
    "lazylibrarian": ["cache", "logs"],
    "tdarr": ["server/Tdarr/Cache", "logs"],
    "meshcentral": ["backup", "logs"],
    "tautulli": ["logs"],
}

# Mots-clés de détection : on cherche ces substrings (lowercase) dans le nom
# du projet compose et dans le chemin du bind mount. Ordre important :
# le premier match gagne (jellyplex avant plex, sonarr-mangas est couvert par sonarr).
DETECT_ORDER = [
    "jellyplex",     # avant plex (contient 'plex')
    "jellyfin",
    "plex",
    "sonarr",
    "radarr",
    "readarr",
    "lidarr",
    "prowlarr",
    "lazylibrarian",
    "tdarr",
    "meshcentral",
    "tautulli",
]


def match_app(*names: str):
    """Retourne la clé d'app si un des noms contient un mot-clé connu, sinon None."""
    joined = " ".join(n.lower() for n in names if n)
    for key in DETECT_ORDER:
        if key in joined:
            return key
    return None


def excludes_for(*names: str, bind_basename: str = None) -> list[str]:
    """Retourne les exclude_patterns pour une app détectée, sinon [].

    bind_basename : si fourni, le mot-clé doit aussi apparaître dans le nom
    du répertoire du bind mount (évite de matcher un sous-chemin quelconque
    comme .../jellyfin/web/config.json).
    """
    key = match_app(*names)
    if not key:
        return []
    if bind_basename and key not in bind_basename.lower():
        return []
    return list(APP_EXCLUDES.get(key, []))
