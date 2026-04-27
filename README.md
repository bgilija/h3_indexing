# H3 Spatial-Temporal Accident Risk Analysis & Driving Simulator

An academic project that combines spatial-temporal indexing of Serbian traffic accident data with an interactive vehicle route simulation. The system uses Uber's H3 hexagonal grid to index historical accident data and assess real-time danger levels as a simulated vehicle moves along a road network.

## Features

- Loads accident open data from Serbian NEZ (National Emergency Server) datasets (2020–2025)
- Indexes accidents spatially and temporally using H3 (resolution 9)
- Routes vehicles between Serbian cities using OpenStreetMap road network data
- Real-time accident risk assessment based on H3 cell density (30-day and 1-hour windows)
- Interactive map visualization with live vehicle position updates
- Color-coded danger level warnings (normal → moderate → danger → extreme)

## Project Structure

```
h3_spatial/
├── dataset/                        # NEZ OpenData accident Excel files (2020–2025)
├── auto_simulator.py               # Vehicle movement simulation class
├── drive_simulator.py              # Map visualization and route planning
├── h3spatial.py                    # Main application entry point
└── serbia_roads.graphml.xml        # Serbian road network (OpenStreetMap)
```

## Technologies

| Library | Purpose |
|---|---|
| [H3](https://h3geo.org/) | Hexagonal spatial indexing |
| [OSMnx](https://osmnx.readthedocs.io/) | Road network loading and graph analysis |
| [NetworkX](https://networkx.org/) | Shortest path routing |
| [Pandas](https://pandas.pydata.org/) | Accident dataset processing |
| [GeoPy](https://geopy.readthedocs.io/) | City geocoding via Nominatim |
| [Matplotlib](https://matplotlib.org/) | Map visualization |
| [Contextily](https://contextily.readthedocs.io/) | OpenStreetMap basemap tiles |

## Requirements

Python 3.10+ is required. Install dependencies with:

```bash
pip install h3 osmnx networkx pandas geopandas geopy matplotlib contextily openpyxl
```

## Usage

Run the main script:

```bash
python h3spatial.py
```

By default, it simulates a vehicle driving from **Vrnjačka Banja** to **Trstenik** at 250 km/h, checking accident risk every 7 simulation steps.

## Configuration

Key constants in `h3spatial.py`:

| Constant | Default | Description |
|---|---|---|
| `H3_RESOLUTION` | `9` | H3 grid precision (higher = finer cells) |
| Initial speed | `250 km/h` | Starting vehicle speed |
| Check interval | Every `7` steps | How often risk is evaluated |
| Risk window | 30 days / 1 hour | Temporal filters for accident lookup |

## Danger Levels

Danger is classified by the total number of historical accidents found in the H3 cell and surrounding 2-ring buffer:

| Accidents | Level |
|---|---|
| < 5 | Normal |
| 5–14 | Umereno opasna deonica (Moderately Dangerous) |
| 15–29 | Opasna deonica (Dangerous) |
| 30+ | Veoma opasna deonica (Extremely Dangerous) |

## Data Source

Accident datasets are sourced from [NEZ OpenData](https://nez.rs/) — the Serbian National Emergency Server open data portal. Files are stored in the `dataset/` directory as `.xlsx` files.

## Key Classes

**`AutoSimulator`** (`auto_simulator.py`)
- Moves a vehicle along a list of route coordinates at a configurable speed
- Tracks progress by segment and exposes `increase_speed()` / `decrease_speed()` controls

**`DriveSimulator`** (`drive_simulator.py`)
- Renders the road network and route on a Matplotlib figure with a basemap
- Updates a vehicle marker at each simulation step

**`h3spatial.py`** (entry point)
- Loads and H3-indexes all accident records
- Calls `check_accident_zone(lat, lon, time)` at each vehicle position
- Orchestrates the simulation loop
