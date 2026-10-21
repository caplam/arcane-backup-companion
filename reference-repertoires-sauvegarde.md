# Référence : répertoires à sauvegarder vs exclure (fusion backup-dictionary + rapport GitHub)

> **Fusion** : ce fichier combine le `backup-dictionary.md` existant (basé sur
> l'analyse de l'infra RK1) et le rapport GitHub des recommandations mainteneurs
> (`/home/fred/rapport-backup-repertoires-docker.md`, 23/08/2026).
> Source de vérité pour le chantier « réduction de la taille des sauvegardes ».

---

## Principe général

Les répertoires excluables peuvent être :
- **Dans des volumes Docker** (nommés) — ex: `immich_thumbs`
- **Dans des bind mounts** — ex: `//mnt/pool/appdata/plex/Cache`

→ Le chantier ABC doit permettre d'exclure ces chemins dans **les deux cas**
(volumes ET bind mounts).

→ **Question de design à trancher** : faut-il présenter ces répertoires au setup ?
Recommandation : **oui, mais marqués par défaut NON sauvegardés** (l'utilisateur
peut les ré-inclure explicitement). Cela évite les surprises et garde le contrôle.

---

## Apps média

### Plex
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | `/config/Library/Application Support/Plex Media Server/` (Preferences.xml, base, plug-ins) | [Plex Support](https://support.plex.tv/articles/201539237-backing-up-plex-media-server-data/) |
| À exclure | `Cache/` (8 Go), `Metadata/` (30 Go), `Media/` (previews, 101 Go), `Cache/Transcode/` | Plex : « you can exclude the Cache directory » |
| Source mainteneur | ✅ Officielle | https://support.plex.tv/articles/201539237-backing-up-plex-media-server-data/ |

### Jellyfin
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | `<data>/jellyfin.db`, `<config>/` | [Jellyfin Docs](https://jellyfin.org/docs/general/administration/backup-and-restore/) |
| À exclure | `cache/`, `transcodes/`, `logs/`, trickplay | Doc officielle : metadata, subtitles, trickplay optionnels |
| Source mainteneur | ✅ Officielle | https://jellyfin.org/docs/general/administration/backup-and-restore/ |

### Jellystat
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | Base Postgres (`pg_dump`), `/app/backend/backup-data/` | [Jellystat](https://github.com/CyferShepard/Jellystat) |
| À exclure | Rien de notable | Pas de doc backup officielle |

---

## Apps de gestion de photos

### Immich
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | Base Postgres (**pg_dump obligatoire**), `UPLOAD_LOCATION/library/`, `profile/` | [Immich Docs](https://docs.immich.app/administration/backup-and-restore) |
| À exclure | `thumbs/`, `encoded-video/`, `upload/` (temporaire), DB binaire (si dump SQL) | Doc officielle |
| Source mainteneur | ✅ Officielle | https://docs.immich.app/administration/backup-and-restore |

---

## Apps de gestion de documents

### Paperless-ngx
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | Volume `paperless_data` (SQLite, config), `paperless_media` (documents) | [Paperless Docs](https://docs.paperless-ngx.com/administration/) |
| À exclure | Redis, logs | Discussion backup : data + media volumes |
| Source mainteneur | ✅ Officielle | https://docs.paperless-ngx.com/administration/ |

### Nextcloud
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | `config/`, `data/`, `custom_apps/`, `themes/`, dump DB | [Nextcloud Docs](https://docs.nextcloud.com/server/stable/admin_manual/maintenance/backup.html) |
| À exclure | `data/appdata_*/preview/` (**très volumineux**), `cache/`, `trashbin/`, `versions/`, `updater-*`, logs | [Issue #7312](https://github.com/nextcloud/server/issues/7312) |
| Source mainteneur | ✅ Officielle | https://docs.nextcloud.com/server/stable/admin_manual/maintenance/backup.html |

---

## Apps d'authentification

### Authentik
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | Base Postgres (toute la config), `/media/`, `/custom-templates/`, `/blueprints/` | [Authentik Docs](https://docs.goauthentik.io/) |
| À exclure | Redis (sessions), logs, geolite (re-téléchargée) | Structure compose officielle |
| Source mainteneur | ⚠️ Partielle | https://docs.goauthentik.io/ |

### Authelia
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | `configuration.yml`, `users_database.yml`, certificats, `db.sqlite3` | [Authelia](https://www.authelia.com/configuration/) |
| À exclure | Logs, cache Redis | Pas de page backup dédiée |
| Source mainteneur | ⚠️ Partielle | https://www.authelia.com/ |

---

## Apps de bookmarking

### Linkwarden
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | Base Postgres (tous les bookmarks), `/data/config/` | [Linkwarden Docs](https://docs.linkwarden.app/) |
| À exclure | Cache de navigation/archives (coûteux à régénérer), Redis | Pas de page backup dédiée |
| Source mainteneur | ⚠️ Partielle | https://docs.linkwarden.app/ |

---

## Apps de monitoring

### Uptime Kuma
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | Base SQLite (`/app/data/kuma.db`), `/app/data/` | [Uptime Kuma](https://github.com/louislam/uptime-kuma) |
| À exclure | Rien de notable | — |
| Source mainteneur | ✅ | — |

### Zabbix
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | Base Postgres (Zabbix), `/etc/zabbix/` (config) | [Zabbix Docs](https://www.zabbix.com/documentation/) |
| À exclure | Historique/trends (optionnel selon rétention) | Doc officielle |
| Source mainteneur | ✅ | — |

---

## Apps de gestion de contenu (arr apps)

### Sonarr / Radarr / Lidarr / Prowlarr (Servarr)
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | Base SQLite (`*.db`), `config.xml` | [Servarr Wiki](https://wiki.servarr.com/) |
| À exclure | `MediaCover/`, `Logs/` | [FAQ Prowlarr](https://wiki.servarr.com/prowlarr/faq#how-do-i-backuprestore-prowlarr) |
| Source mainteneur | ✅ Officielle | https://wiki.servarr.com/ |

### Bazarr
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | `bazarr.db`, `config.ini` | [Bazarr Wiki](https://wiki.bazarr.media/) |
| À exclure | `log/`, `cache/` (⚠️ exclure avec précaution : re-vérifie tous les fichiers → trafic API) | Wiki |
| Source mainteneur | ⚠️ Partielle | https://wiki.bazarr.media/ |

---

## Apps de téléchargement

### SABnzbd
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | `sabnzbd.ini`, `admin/` (queue+historique SQLite), `scripts/` | [SABnzbd Wiki](https://sabnzbd.org/wiki/advanced/directory-setup) |
| À exclure | `incomplete/`, `complete/` (fichiers téléchargés), `logs/`, `.nzb Backup Folder`, `Cache/` | Doc officielle |
| Source mainteneur | ✅ Officielle | https://sabnzbd.org/wiki/advanced/directory-setup |

### Deluge
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | `/config/` : `core.conf`, `web.conf`, `auth`, `ssl/`, `state/` | [Deluge Docs](https://deluge.readthedocs.io/) |
| À exclure | `downloads/`, `torrents/` (⚠️ torrents en seed perdent leur tracking) | Pas de page backup dédiée |
| Source mainteneur | ⚠️ Partielle | https://deluge.readthedocs.io/ |

---

## Automatisation / domotique

### Home Assistant
| Champ | Valeur | Source |
|---|---|---|
| Répertoires essentiels | `/config/` (configuration.yaml, secrets, .storage, custom_components) | [HA Docs](https://www.home-assistant.io/common-tasks/container/) |
| À exclure | `home-assistant_v2.db` (historique, ⚠️ perte de l'historique si exclu), `deps/`, `tts/`, `media/`, `backups/` | [Recorder](https://www.home-assistant.io/integrations/recorder/) |
| Source mainteneur | ⚠️ Pas de reco officielle d'exclusion | — |

---

## Résumé des gains

| App | Gain potentiel | Exclusions |
|---|---|---|
| Plex | **Très élevé** (~140 Go) | Cache, Metadata, Media |
| Nextcloud | **Très élevé** | preview/, cache/, trashbin/, versions/ |
| Immich | **Élevé** | thumbs/, encoded-video/, upload/ |
| Jellyfin | **Élevé** | cache/, transcodes/, logs/ |
| Home Assistant | Moyen-élevé | home-assistant_v2.db (⚠️ historique) |
| SABnzbd | Élevé | incomplete/, complete/, logs/ |
| Deluge | Élevé | downloads/, torrents/ |
| *Arr (x5) | Faible-moyen | MediaCover/, Logs/ |
| Autres | Variable | Redis, logs |

---

## Prochaines étapes (chantier 1)

1. **Enrichir le setup ABC** : marquer par défaut NON sauvegardés les répertoires
   re-créables (cache, previews, thumbs, transcodes, logs), dans les volumes ET
   les bind mounts
2. **Permettre la ré-inclusion explicite** par l'utilisateur au setup
3. Vérifier les gains réels (comparaison avant/après taille de backup)
