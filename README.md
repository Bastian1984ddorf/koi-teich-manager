# Koi & Teich Manager

Digitale Teichverwaltung für Home Assistant OS. Beta 1.2.0.

## Funktionen

- Wasserwerte manuell und per Home Assistant erfassen; Verlauf, CSV und individuell konfigurierbare Ampel.
- Fischsteckbriefe mit Profilfoto, Fotohistorie, Züchter, Händler, Herkunft, Schlupfjahr, Kaufpreis und Wachstumsdiagrammen.
- Fischbezogene Gesundheits- und Behandlungshistorie, Druckansicht (PDF über Browser).
- Teichrechner: Volumen, Wasserwechsel und Kosten, Salzmenge und Umrechnung von Herstellerangaben.
- Teichtagebuch und Aufgabenverwaltung.
- Optionale Kamera-Entität mit regelmäßig aktualisierten Einzelbildern.
- JSON-Datensicherung einschließlich Fischfotos.

## Installation

[![Repository zu Home Assistant hinzufügen](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https://github.com/Bastian1984ddorf/koi-teich-manager)


1. Home Assistant: Einstellungen → Apps → App installieren.
2. Im Menü oben rechts (⋮) „Repositories“ öffnen.
3. Die URL dieses GitHub-Repositories hinzufügen.
4. Koi & Teich Manager installieren, starten und in der Seitenleiste anzeigen lassen.

Unterstützte Architekturen: amd64 und aarch64. Das Image wird beim Installieren auf dem Gerät aus dem Dockerfile gebaut. Internetzugriff zum Abruf des Python-Basisimages ist notwendig. Kein HACS erforderlich.

## Hinweise

Die App ist eine responsive Weboberfläche innerhalb von Home Assistant; keine eigenständige Android- oder iOS-App. Die Daten werden unter `/data/pond.json` gespeichert. Sensoren und Kamera sind optional. Die Wasserampel liefert allgemeine Orientierung, keine tiermedizinische Diagnose. Einheiten und chemische Messmethoden müssen zusammenpassen.

Beta: Version 1.1.0 wurde aus diesem Repository auf einem HA-System installiert. Für 1.2.0 wurden API-Datenübernahme, Foto- und Backup-Speicherung sowie die Rechnerlogik lokal getestet. Der vollständige Browsertest, das Update auf realem HA, aarch64 und eine unabhängige Sicherheitsprüfung stehen noch aus. Bitte regelmäßig Backups anlegen.

Wer bereits eine lokale Installation nutzt: JSON-Backup exportieren, neue Repository-App separat installieren und das Backup dort importieren. Die alte App erst entfernen, wenn die Daten vollständig übernommen wurden. Die beiden Installationen haben unterschiedliche IDs und Datenspeicher.

Bei Updates derselben Repository-App bleiben die Daten im bestehenden Datenverzeichnis. Vor dem Update ein JSON-Backup exportieren. Nicht deinstallieren.

Fehler und Wünsche bitte unter Issues melden. Keine Tokens, Backups oder privaten Kameradaten posten.
