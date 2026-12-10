# Einrichtung

1. App starten und Weboberfläche öffnen.
2. Unter Einstellungen den Teichnamen und das Volumen eintragen.
3. Optional Entitäten laden, Sensoren den passenden Messgrößen zuordnen und das Speicherintervall einstellen. Einheiten und Messmethoden müssen übereinstimmen.
4. Optional Kamera-Entität (camera.*) manuell eingeben und Aktualisierungsintervall wählen. Das Bild ist eine Folge von Einzelbildern, kein Videostream.
5. Einstellungen speichern. Wasserwerte ohne Sensor manuell erfassen.

## Sicherung

JSON-Backup unter Einstellungen exportieren und sicher aufbewahren. Bei einem normalen Versionsupdate dieselbe App aktualisieren, nicht deinstallieren. Beim Wechsel von einer lokalen Installation zur Repository-App ist ein Export und Import erforderlich.

## Wasserwerte

Allgemeine Richtwerte dienen nur der Orientierung. Jahreszeit, Temperatur, pH, Messmethode und Fischbestand berücksichtigen. Keine automatische Dosierung.

## Datenschutz

Die App nutzt die Home-Assistant-API zum Lesen von Sensorzuständen und Kamerabildern und speichert Daten in ihrem eigenen Datenverzeichnis. Kein separater Host-Port ist konfiguriert. Backups enthalten ggf. private Fotos und Einstellungen. Keine Backups oder Zugangsdaten veröffentlichen.

## Fischprofile und Fotohistorie

Unter Fische → Bearbeiten lassen sich die neuen Stammdaten optional erfassen. Fotohistorie speichert bis zu 20 zusätzliche Fotos je Fisch mit Datum und Beschreibung. Bilder werden im Browser komprimiert. Im Teichtagebuch die Kategorie Gesundheit / Beobachtung oder Behandlung dokumentiert und den betreffenden Fisch auswählen; die Einträge erscheinen im Steckbrief. Über Drucken / PDF den Druckdialog des Desktop-Browsers öffnen und bei Bedarf als PDF speichern; mobile HA-WebViews unterstützen diesen Dialog möglicherweise nicht.

## Rechner

Rechteck: Länge × Breite × mittlere Wassertiefe × 1000; oval: zusätzlich π/4. Unregelmäßige Formen und Stufen nur näherungsweise. Wasserwechsel und Kosten beziehen sich auf einen einzelnen Wechsel. Salz und Dosierung rechnen ausschließlich vom Nutzer eingegebene Mengen und Herstellerangaben um; keine Behandlungsempfehlungen, keine automatische Dosierung.

## Update auf 1.2.0

Vor dem Update ein Backup exportieren. Die App aus demselben Repository aktualisieren, nicht löschen. Alte Daten und Backups bleiben lesbar. Ein Restore ersetzt den aktuellen Datenbestand; die JSON-Datei darf höchstens 100 MB groß sein (je nach Proxy oder Gerät kann ein geringeres Limit gelten). Nicht mit alten App-Versionen zurückspielen, da neue Felder dabei verloren gehen können.
