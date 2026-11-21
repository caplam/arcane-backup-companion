# Release Notes — v2.2.0

## Migration Arcane v2 → v3

### Contexte
Arcane a publié sa v3 avec une nouvelle API (endpoints `/agents` au lieu de `/environments`, actions `up`/`down` via query params, streaming NDJSON pour les déploiements). ABC v2.1.0 était incompatible avec cette nouvelle API.

### Changements

#### `api.py` — Migration complète vers l'API v3
- **Endpoints** : `/environments` → `/agents`
- **Actions** : `/up` et `/down` → `?action=up` et `?action=down`
- **Déploiement** : `/deploy` retourne maintenant un **stream NDJSON** (au lieu d'une réponse JSON unique)
- **Compose** : `envContent` est maintenant retourné si le `.env` existe et est non vide, **indépendamment** de `env_file:` dans le compose

#### `backup.py` — Simplification
- **Retire** la fonction `_backup_env_file_remote()` (workaround SSH, plus nécessaire puisque l'API v3 retourne `envContent`)
- Le `.env` est maintenant sauvegardé **exclusivement** via l'API (`envContent`), y compris pour les hosts SSH

### Impact pour l'utilisateur
- **Aucun** : la migration est transparente. Les backups continuent de fonctionner comme avant.
- **Nouveau** : le `.env` est sauvegardé **même si** le compose ne référence pas `env_file:` (comportement plus robuste que v2, où seul le `.env` racine était sauvegardé).

### Pièges
- **`.env` vides** : les `.env` vides (créés par défaut par Arcane à la création d'un projet) **ne sont pas sauvegardés** (normal, rien à sauvegarder).
- **Permissions** : aucune évolution requise. La clé API existante fonctionne avec v3.

### Tests
- **Testé sur Arcane v3.0.1** (prod) : les 24 projets sauvegardés sans erreur
- **Testé sur 2 nuits** (17/11 et 18/11) : les backups fonctionnent correctement

### Compatibilité
- **Arcane v3** : ✅ Compatible
- **Arcane v2** : ❌ Incompatible (migration obligatoire)

### Liens
- **Code** : https://github.com/caplam/arcane-backup-companion
- **CHANGELOG** : https://github.com/caplam/arcane-backup-companion/blob/main/CHANGELOG.md
