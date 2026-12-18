# Changelog

## 2.3.2 — 2026-12-18

### Visibilité des erreurs SSH et vérification du redémarrage de l'agent

**Bug** : en cas d'échec du redémarrage d'un agent par SSH, seuls 200 caractères du stderr distant étaient loggués. Un avertissement cosmétique (mise à jour de known_hosts refusée par le filesystem distant, faute de support des hard links) pouvait consommer tout le budget et masquer la vraie erreur. De plus, rien ne vérifiait que l'agent avait effectivement rejoint le serveur après le `compose up -d` : un code de retour à 0 était loggué « redémarré » alors que l'agent pouvait rester hors ligne des heures.

**Fix** :
- le stderr distant est loggé en entier après filtrage des lignes de bruit connues (known_hosts), la vraie erreur est ainsi lisible directement ;
- après chaque tentative de démarrage d'agent par SSH, un polling API (60 s) confirme que l'agent est en ligne ; une erreur explicite est logguée sinon.

## 2.3.1 — 2026-12-17

### Fix : polling du statut des backups de volumes

**Bug** : `check_volume_backup_status()` cherchait l'activité dont le `resourceId` correspond au `backup_id`, or l'API range l'ID du backup dans `metadata.backupId` (`resourceId` = nom du volume). Le match n'aboutissait jamais → avertissement « statut inconnu après 5min » alors que le backup avait réussi. De plus le statut d'échec renvoyé par l'API est `failed` (le code testait `failure`) : un échec était traité comme « en cours » puis « inconnu ».

**Fix** : recherche de l'activité via `metadata.backupId` ; acceptation des statuts `failed` et `failure`.

## 2.3.0 — 2026-11-28

### Backup des volumes Docker via l'API Arcane v3

**Contexte** : ABC gère désormais les backups des volumes Docker via l'API Arcane (per-volume), au lieu de les télécharger et de les supprimer. La rétention est déléguée à Arcane (rustic, 30 jours).

**Changements** :

- **`api.py`** :
  - `trigger_volume_backup()` : déclenche un backup de volume via `POST /agents/{id}/volumes/{name}/backups`
  - `check_volume_backup_status()` : vérifie le statut via `GET /agents/{id}/activities` (resourceId = backup_id)
  - Suppression des fonctions obsolètes : `create_volume_backup`, `download_volume_backup`, `delete_volume_backup`

- **`backup.py`** :
  - `_backup_volumes()` : simplifié — déclenche le backup, poll le statut, pas de download/delete
  - Le stop/start du projet est géré par `backup_project()` (stop toujours si running)
  - Ajout du module `time` pour le polling

- **`restore.py`** :
  - Retire les imports obsolètes

- **`__init__.py`** :
  - Version bump 2.2.0 → 2.3.0

### Permissions API requises

ABC nécessite les permissions suivantes sur la clé API Arcane :

| Permission | Usage |
|---|---|
| `agents:list` | Lister les agents (hosts) |
| `agents:read` | Lire les détails, projets, conteneurs, volumes |
| `projects:stop` | Arrêter un projet avant backup |
| `projects:start` | Redémarrer un projet après backup |
| `system-backups:list` | Lister les backups et activités |
| `system-backups:read` | Voir les policies et configs |
| `system-backups:create` | Déclencher les backups de volumes |

### Périmètre

- **ABC gère** : les volumes Docker **hors Nextcloud**
- **Nextcloud** : gère ses propres backups et updates (exclu du périmètre ABC)
- **Rétention** : gérée par Arcane (rustic, 30 jours par défaut)

### Flux par volume

1. ABC stoppe le projet (toujours, si running)
2. ABC appelle `POST /agents/{id}/volumes/{name}/backups`
3. Arcane exécute le backup et le stocke sur NFS `/backups`
4. ABC poll `GET /agents/{id}/activities` jusqu'à `succeeded`/`failed` (max 5min)
5. ABC démarre le projet (si was_running)

## 2.2.0 — 2026-11-17

### Migration Arcane v2 → v3

**Contexte** : Arcane a publié sa v3 avec une **nouvelle API** (endpoints `/agents` au lieu de `/environments`, actions `up`/`down` via query params, streaming NDJSON pour les déploiements). ABC v2.1.0 était incompatible avec cette nouvelle API.

**Changements** :

- **`api.py`** : migration complète vers l'API v3
  - Endpoints `/environments` → `/agents`
  - Actions `up`/`down` : `/up` et `/down` → `?action=up` et `?action=down`
  - Déploiement : `/deploy` retourne maintenant un **stream NDJSON** (au lieu d'une réponse JSON unique)
  - Runtime : `/runtime` → `/runtime` (inchangé, mais la structure de la réponse a évolué)
  - Compose : `/compose` → `/compose` (inchangé, mais `envContent` est maintenant retourné si le `.env` existe et est non vide, **indépendamment** de `env_file:` dans le compose)

- **`backup.py`** : simplification
  - Retire la fonction `_backup_env_file_remote()` (workaround SSH, plus nécessaire puisque l'API v3 retourne `envContent`)
  - Le `.env` est maintenant sauvegardé **exclusivement** via l'API (`envContent`), y compris pour les hosts SSH

- **`config.yaml`** : mise à jour pour v3
  - Les URLs et les permissions sont inchangées (la clé API existante fonctionne avec v3)

### Impact pour l'utilisateur

- **Aucun** : la migration est transparente. Les backups continuent de fonctionner comme avant.
- **Nouveau** : le `.env` est sauvegardé **même si** le compose ne référence pas `env_file:` (comportement plus robuste que v2, où seul le `.env` racine était sauvegardé).

### Pièges

- **`.env` vides** : les `.env` vides (créés par défaut par Arcane à la création d'un projet) **ne sont pas sauvegardés** (normal, rien à sauvegarder).
- **Permissions** : aucune évolution requise. La clé API existante fonctionne avec v3.

## 2.1.0 — 2026-10-17

### Détection des bind mounts relatifs et des fichiers .env nommés

**Contexte** : certains projets Arcane utilisent des bind mounts avec des
chemins relatifs (`./config.yaml`) ou des fichiers `.env` nommés
(`dashboard.env`, `proxy.env`). Ces fichiers étaient **silencieusement
ignorés** par ABC — ni détectés par le setup, ni sauvegardés par le run.

**Changements** :

- **`_discover_bind_mounts_from_compose()`** accepte maintenant les chemins
  relatifs (`./...` et `../...`) en plus des chemins absolus. Les chemins
  relatifs sont résolus par rapport au dossier du projet
  (`projects_dir/<project_name>`). Un paramètre `projects_dir` et
  `project_name` a été ajouté à la signature.

- **`_save_compose_files()`** sauvegarde maintenant :
  - Tous les fichiers compose reconnus (`compose.yaml`, `docker-compose.yml`,
    `compose.override.yaml`, etc.) et pas seulement celui déclaré dans la config.
  - Le fichier `.env` racine.
  - Tous les fichiers `.env` nommés déclarés dans le compose
    (`dashboard.env`, `proxy.env`, ...) — découverts soit dans le compose,
    soit par scan du répertoire du projet.

- **Nouvelle fonction** `_named_env_files_from_compose()` : extrait les noms
  de fichiers `env_file` d'un compose YAML. Gère les deux formes (string
  et list).

- **Version** : `2.1.0`. La version est maintenant lue depuis `__init__.py`
  dans `--status` (plus de version codée en dur).

### Impact pour l'utilisateur

- **Nouveau** : les projets avec des `env_file` nommés (ex: netbird avec
  `dashboard.env` et `proxy.env`) voient leurs fichiers sauvegardés
  automatiquement. Aucun changement de config requis.

- **Nouveau** : les bind mounts relatifs (`./config.yaml`) sont détectés
  par le setup et sauvegardés. Pour les projets existants, il faut soit
  relancer le setup du projet, soit ajouter manuellement le chemin résolu
  dans `config.yaml`.

- **Compose multi-fichiers** : si un projet a un `docker-compose.yml` ET un
  `compose.override.yaml`, les deux sont sauvegardés.

## 2.0.0 — 2026-10-17

### Rétention : nouvelle stratégie alignée sur Arcane

**Contexte** : les volumes Docker nommés sont sauvegardés par **Arcane** (cron quotidien,
rétention glissante, format incremental rustic). ABC ne sauvegarde que les **bind mounts**,
le compose et les `.env`. Les deux systèmes ont désormais des rétentions indépendantes
mais cohérentes.

**Changements** :

- **`keep_monthly` supprimé des politiques par défaut** : les snapshots mensuels
  (1er du mois, conservés 6 mois) n'avaient plus de volume correspondant au-delà
  de la fenêtre de rétention Arcane (30 jours max). Ils étaient incohérents :
  un snapshot mensuel d'ABC ne pouvait pas être restauré avec un volume Docker
  de la même date.

- **Nouvelle politique par défaut** : `7 daily + 4 weekly` (au lieu de `7d/4w/6m`).
  La rétention maximale est d'environ **5 semaines** (7 jours de daily + 4 semaines
  de weekly), ce qui reste dans la fenêtre des 30 jours d'Arcane.

  | Avant (1.x) | Après (2.0) |
  |---|---|
  | `default`: 7d / 4w / 6m (~6 mois) | `default`: 7d / 4w / 0m (~5 semaines) |
  | `weekly`: 0d / 4w / 6m (~6 mois) | `weekly`: 0d / 4w / 0m (~4 semaines) |
  | `monthly`: 0d / 0w / 12m (1 an) | **supprimée** |
  | `unlimited`: 0d / 0w / 0m | `unlimited` (inchangée) |
  | `custom`: libre | `custom` (avec `keep_monthly` max 30) |

- **Validation** : `RetentionPolicy.__post_init__` rejette `keep_monthly > 30`
  avec un message explicatif (les volumes Arcane ne sont pas conservés au-delà
  de 30 jours).

- **Setup** : le menu de choix de rétention ne propose plus l'option "Monthly".
  L'option "Custom" plafonne `keep_monthly` à 30 avec un avertissement.

- **`--status`** : affiche la version du logiciel.

### Impact pour l'utilisateur

- **Migration automatique** : `config.yaml` existant — les `keep_monthly: 6` sont
  à passer à `0` (ou laisser tel quel, le prune GFS les ignorera car les snapshots
  mensuels seront purgés au premier run avec la nouvelle politique).

- **Arcane** : la rétention des volumes dans l'UI Arcane doit être réglée à **30**
  (au lieu de 7) pour couvrir la fenêtre de rétention d'ABC.

- **Restore** : les snapshots d'ABC (bind mounts) et les volumes (Arcane) se
  restaurent séparément. Pour un restore complet :
  1. Restaurer le snapshot d'ABC (bind mounts + compose + .env)
  2. Restaurer le volume le plus récent depuis le store Arcane
