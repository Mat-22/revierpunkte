[English version below](#about-the-app)

# Über die App
Diese App dient dazu, die Ordnungspunkte auf Freizeiten zu erfassen und die Punkte automatisch zu gewichten und auszuwerten.
Dabei erfolgt zusätzlich eine Auswertung, welche Zimmer den Ordnungswettkampf gewinnen

# Software und Frameworks
Die Anwendung wird von Flask gehostet und nutzt das Bootstrap-Framework

# Abhängigkeiten
+ Natürlich `python`
+ Python-Bibliotheken `flask, flask-login, flask_sqlalchemy, werkzeug, matplotlib`
+ Die Datei `static/pw.txt` anlegen und ein Passwort in die erste Zeile hinzufügen

# Ausführen
## Direkt
```bash
python3 app.py <port>
```
Und im Browser auf `localhost:port` öffnen

Die App kann gut im screen oder via cron gestartet werden
## Docker
+ Dockerimage mit den vorhandenen Dateien bauen oder von releases herunterladen
+ (mount-Verzeichnis für die Datenbank anlegen)
+ image mit port und bind starten

    ```bash
    docker run -d -p 1848:1848 -v $(pwd)/mountdir:/app/instance/ <image-ID>
    ```

# Verwendung
Erstmaliger Aufruf -> Umleitung zum Login; Passwort eingeben
#
## Header
+ Rückkehr auf [Startseite](#hauptseite) über "Ordnungspunkte-Verwaltung" oder "Start"
+ [Auswertungsseite](#auswertung)
+ [Einstellungen](#konfiguration)
+ DB-Export (download im Browser)
+ Logout

## Hauptseite
## Zimmer anlegen
1. Zimmer hinzufügen
2. Namen vergeben
3. Revier notieren
4. Gewichtung der Trockenanteile des Revieres angeben
## DB schreiben
+ "Zimmer sichern"
## Zimmer löschen
+ _Mülleimer_ betätigen
+ Bestätigen
## Punkten
+ _Punktung_
+ weiter bei [Punktung](#punktung)

## Auswertung
+ Auflistung der Zimmer und ihrer Punkte; absteigend

## Konfiguration
+ Maximale Punkte im Textfeld anpassen
+ Kategorien entfernen
+ Kategorien hinzufügen
+ **Änderungen schreiben**
---
+ Alle Zimmer entfernen (Maxpoints bleiben erhalten)
    + Um alles zu löschen DB entfernen und App neu starten

# Punktung
## Generelles
+ Täglich werden je einmal die Reviere und zweimal die Zimmer bewertet
+ Am Donnerstag ist Marktkauf- ach nee, Punktetag und alle Punkte zählen doppelt
## Durchführung
+ Je die erreichten Punkte angeben, ggf. in Kommentaren Gründe für abzug erwähnen
+ _Änderungen schreiben_
+ Gewichtungen und Verdopplungen werden in der Auswertung direkt berechnet

---
---
# About the App
This app is used to record cleanliness points on group trips and automatically weight and evaluate those points.
An evaluation is also performed to determine which rooms win the cleanliness competition

# Software and Frameworks
The application is hosted by Flask and uses the Bootstrap framework

# Dependencies
+ Of course `python`
+ Python libraries `flask, flask-login, flask_sqlalchemy, werkzeug, matplotlib`
+ Create the file `static/pw.txt` and add a password on the first line

# Running
## Directly
```bash
python3 app.py <port>
```
And open `localhost:port` in your browser

The Application can easily be run in a screen or using cron
## Docker
+ Build docker imgage from files in the repository manually or download it from releases
+ (create mount directory for direct access to the db)
+ run docker container

    ```bash
    docker run -d -p 1848:1848 -v $(pwd)/mountdir:/app/instance/ <image-ID>
    ```

# Usage
First visit -> Redirect to login; enter password
#
## Header
+ Return to the [Home page](#home-page) via "Ordnungspunkte-Verwaltung" or "Start"
+ [Evaluation page](#evaluation)
+ [Settings](#configuration)
+ DB export (download in the browser)
+ Logout

## Home page
## Create rooms
1. Add room
2. Assign name
3. Note area
4. Specify weighting of the dry-area portions of the area
## Write to DB
+ "Save rooms"
## Delete rooms
+ Press the _trash can_
+ Confirm
## Scoring
+ _Scoring_
+ continue at [Scoring](#punktung)

## Evaluation
+ Listing of rooms and their points; descending

## Configuration
+ Adjust maximum points in the text field
+ Remove categories
+ Add categories
+ **Write changes**
---
+ Remove all rooms (Maxpoints remain preserved)
    + To delete everything remove the DB and restart the app

# Scoring
## General
+ Each area is rated once daily and rooms are rated twice daily
+ On Thursday is market-buy—no wait, point day and all points count double
## Procedure
+ Enter the points achieved for each, optionally mention reasons for deductions in comments
+ _Write changes_
+ Weightings and doublings are calculated directly in the evaluation