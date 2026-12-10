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
