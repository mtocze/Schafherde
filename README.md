# Schafherde

Python-Beispiele für Steering Behaviors nach Craig Reynolds. Das Projekt zeigt, wie einfache vektorbasierte Regeln zu organisch wirkender Bewegung führen: Suchen, Fliehen, Verfolgen, Ausweichen, Wandern und Begrenzung auf eine Spielfläche.

## Überblick

Das Repository enthält ein erklärendes Jupyter Notebook und zwei interaktive Pygame-Demos. Die Kernlogik liegt in einem gemeinsamen Python-Modul, sodass die Algorithmen unabhängig von der jeweiligen Visualisierung nachvollziehbar bleiben.

## Demo

### Suchen und Fliehen

![Suchen und Fliehen](assets/suchen_fliehen.gif)

### Verfolgen und Ausweichen

![Verfolgen und Ausweichen](assets/verfolgen_ausweichen.gif)

## Inhalte

- `Schafherde.ipynb`: Notebook mit Erklärungen, Trajektorienplots und Animationen
- `steuerungsverhalten.py`: wiederverwendbare Steering-Behavior-Funktionen
- `pygame_suchen_fliehen.py`: interaktive Demo für Suchen, Ankommen und Fliehen
- `pygame_verfolgen_ausweichen.py`: interaktive Demo für Verfolgen, Ausweichen, Wandern und Begrenzung
- `requirements.txt`: Python-Abhängigkeiten
- `assets/`: Beispielaufnahmen der Pygame-Demos als GIF
- `docs/`: Referenzmaterialien, falls im Repository enthalten
- `LICENSE`: MIT-Lizenz

## Implementierte Verhaltensweisen

- `seek`: Bewegung in Richtung eines Zielpunkts
- `arrive`: Zielsuche mit Abbremsen in Zielnähe
- `flee`: Flucht vor einer Bedrohung innerhalb eines Panic-Radius
- `pursue`: Verfolgung eines bewegten Ziels mit Vorhersage
- `evade`: Ausweichen vor der vorhergesagten Position eines Verfolgers
- `wander`: weich variierende Zufallsbewegung ohne abruptes Richtungsrauschen
- `containment`: Begrenzung auf eine erlaubte Fläche über eine vorhergesagte Zukunftsposition

## Voraussetzungen

- Python 3.11 oder 3.13 empfohlen
- NumPy
- Matplotlib
- Jupyter Notebook oder JupyterLab
- Pygame

Hinweis: Mit Python 3.14 kann die Installation von `pygame` fehlschlagen, falls noch kein passendes Wheel verfügbar ist. Unter Windows ist deshalb Python 3.11 oder 3.13 die robustere Wahl.

## Installation

```bash
git clone https://github.com/<username>/Schafherde.git
cd Schafherde
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Abhängigkeiten installieren:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Unter Windows kann gezielt eine Python-Version gewählt werden:

```powershell
py -3.11 -m venv .venv
```

## Nutzung

Notebook starten:

```bash
jupyter notebook Schafherde.ipynb
```

Suchen/Fliehen-Demo starten:

```bash
python pygame_suchen_fliehen.py
```

Verfolgen/Ausweichen-Demo starten:

```bash
python pygame_verfolgen_ausweichen.py
```

In beiden Pygame-Demos beendet `Esc` das Programm. In der Suchen/Fliehen-Demo setzt die linke Maustaste ein neues Ziel für das Schaf.

## Projektstruktur

```text
.
|-- Schafherde.ipynb
|-- steuerungsverhalten.py
|-- pygame_suchen_fliehen.py
|-- pygame_verfolgen_ausweichen.py
|-- requirements.txt
|-- assets/
|   |-- suchen_fliehen.gif
|   `-- verfolgen_ausweichen.gif
|-- docs/
|   `-- Steering Behaviors For Autonomous Characters.pdf
|-- .gitignore
|-- LICENSE
`-- README.md
```

## Hintergrund

Die Beispiele orientieren sich an Craig Reynolds' Paper *Steering Behaviors For Autonomous Characters* und verwenden ein einfaches Fahrzeugmodell: Steering-Kräfte werden begrenzt, auf die Geschwindigkeit integriert und anschließend durch eine maximale Geschwindigkeit beschränkt.

## Lizenz

Dieses Projekt steht unter der MIT-Lizenz. Siehe `LICENSE`.
